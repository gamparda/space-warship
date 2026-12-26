#pragma once
#include <chrono>
// Minimal HTTP + WebSocket transport (RFC 6455), non-blocking, single thread. Windows and POSIX.
#ifdef _WIN32
#define NOMINMAX
#include <winsock2.h>
#include <ws2tcpip.h>
using Sock = SOCKET;
inline bool wouldBlock() { return WSAGetLastError() == WSAEWOULDBLOCK; }
inline void setNB(Sock s) { u_long v = 1; ioctlsocket(s, FIONBIO, &v); }
#else
#include <arpa/inet.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <sys/select.h>
#include <sys/socket.h>
#include <unistd.h>
#include <cerrno>
using Sock = int;
#define INVALID_SOCKET (-1)
#define closesocket close
inline bool wouldBlock() { return errno == EAGAIN || errno == EWOULDBLOCK; }
inline void setNB(Sock s) { fcntl(s, F_SETFL, fcntl(s, F_GETFL) | O_NONBLOCK); }
#endif
#include <array>
#include <cstdint>
#include <string>
#include <vector>

inline std::array<uint8_t, 20> sha1(std::string m) {
    uint32_t h[5] = {0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0};
    uint64_t bits = m.size() * 8; m += char(0x80);
    while (m.size() % 64 != 56) m += '\0';
    for (int i = 7; i >= 0; i--) m += char(bits >> (8 * i));
    auto rol = [](uint32_t v, int n) { return v << n | v >> (32 - n); };
    for (size_t o = 0; o < m.size(); o += 64) {
        uint32_t w[80];
        for (int i = 0; i < 16; i++) w[i] = uint32_t(uint8_t(m[o + 4 * i])) << 24 | uint32_t(uint8_t(m[o + 4 * i + 1])) << 16 | uint32_t(uint8_t(m[o + 4 * i + 2])) << 8 | uint8_t(m[o + 4 * i + 3]);
        for (int i = 16; i < 80; i++) w[i] = rol(w[i - 3] ^ w[i - 8] ^ w[i - 14] ^ w[i - 16], 1);
        uint32_t a = h[0], b = h[1], c = h[2], d = h[3], e = h[4];
        for (int i = 0; i < 80; i++) {
            uint32_t f, k;
            if (i < 20) f = (b & c) | (~b & d), k = 0x5A827999; else if (i < 40) f = b ^ c ^ d, k = 0x6ED9EBA1;
            else if (i < 60) f = (b & c) | (b & d) | (c & d), k = 0x8F1BBCDC; else f = b ^ c ^ d, k = 0xCA62C1D6;
            uint32_t t = rol(a, 5) + f + e + k + w[i]; e = d; d = c; c = rol(b, 30); b = a; a = t;
        }
        h[0] += a; h[1] += b; h[2] += c; h[3] += d; h[4] += e;
    }
    std::array<uint8_t, 20> r;
    for (int i = 0; i < 20; i++) r[i] = uint8_t(h[i / 4] >> (24 - 8 * (i % 4)));
    return r;
}
inline std::string base64(const uint8_t* p, size_t n) {
    static const char* A = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    std::string o;
    for (size_t i = 0; i < n; i += 3) {
        uint32_t v = p[i] << 16 | (i + 1 < n ? p[i + 1] << 8 : 0) | (i + 2 < n ? p[i + 2] : 0);
        o += A[v >> 18]; o += A[v >> 12 & 63]; o += i + 1 < n ? A[v >> 6 & 63] : '='; o += i + 2 < n ? A[v & 63] : '=';
    }
    return o;
}

struct Conn {
    Sock s; std::string in, out; bool ws = false, closing = false, dead = false, bye = false; std::chrono::steady_clock::time_point till;
    static constexpr size_t MAX_MSG = 4096, MAX_OUT = 4u << 20;
    void frame(int op, const std::string& p) {
        if (dead || closing) return;
        out += char(0x80 | op);
        if (p.size() < 126) out += char(p.size());
        else if (p.size() < 65536) { out += char(126); out += char(p.size() >> 8); out += char(p.size()); }
        else { out += char(127); for (int i = 7; i >= 0; i--) out += char(uint64_t(p.size()) >> (8 * i)); }
        out += p;
        if (out.size() > MAX_OUT) dead = true;          // client cannot keep up
    }
    void text(const std::string& p) { frame(1, p); }
    void pump() {
        char b[8192];
        for (;;) {
            int n = recv(s, b, sizeof b, 0);
            if (n > 0 && closing) continue;                                      // whatever still comes is not read any more
            if (n > 0) { in.append(b, n); if (in.size() > 65536) { dead = true; return; } if (n < int(sizeof b)) return; }
            else { if (n == 0 || !wouldBlock()) dead = true; return; }
        }
    }
    void flush() {
        size_t o = 0;
        while (o < out.size()) {
#ifdef MSG_NOSIGNAL
            int n = send(s, out.data() + o, int(std::min<size_t>(out.size() - o, 65536)), MSG_NOSIGNAL);       // a client that vanished must not end the server
#else
            int n = send(s, out.data() + o, int(std::min<size_t>(out.size() - o, 65536)), 0);
#endif
            if (n > 0) o += n; else { if (!wouldBlock()) dead = true; break; }
        }
        out.erase(0, o);
        if (!closing || !out.empty()) return;                                    // a socket closed with something unread in it takes our last words along: say that we are done, let them hang up, wait half a second at most
        auto now = std::chrono::steady_clock::now(); if (!bye) bye = true, till = now + std::chrono::milliseconds(500), shutdown(s, 1); else if (now > till) dead = true;
    }
    // Pops complete text messages.
    std::vector<std::string> messages() {
        std::vector<std::string> r;
        while (!dead && in.size() >= 2) {
            uint8_t a = in[0], b = in[1]; size_t n = b & 127, h = 2;
            if (!(a & 0x80) || (a & 0x70) || !(b & 0x80) || n == 127) { dead = true; break; }   // we accept small masked unfragmented frames
            if (n == 126) { if (in.size() < 4) break; n = uint8_t(in[2]) << 8 | uint8_t(in[3]); h = 4; }
            if (n > MAX_MSG) { dead = true; break; }
            if (in.size() < h + 4 + n) break;
            std::string p = in.substr(h + 4, n);
            for (size_t i = 0; i < n; i++) p[i] ^= in[h + i % 4];
            in.erase(0, h + 4 + n);
            int op = a & 15;
            if (op == 1) r.push_back(p); else if (op == 9) frame(10, p); else if (op == 8) { frame(8, p.substr(0, 2)); closing = true; } else if (op != 10) dead = true;
        }
        return r;
    }
};
