// SpaceWarship_DEBUG.exe: runs the game straight from the sources next to it, with the debug server and a live log.
#include <windows.h>
#include <cstdio>
#include <string>
static int fail(const wchar_t* m) { MessageBoxW(nullptr, m, L"SpaceWarship DEBUG", MB_ICONERROR); return 1; }
int wmain(int argc, wchar_t** argv) {
    SetConsoleOutputCP(CP_UTF8); SetConsoleTitleW(L"SpaceWarship DEBUG");
    wchar_t me[4096], engine[4096]; GetModuleFileNameW(nullptr, me, 4096);
    std::wstring root(me); root.resize(root.find_last_of(L'\\'));
    std::wstring project = root + L"\\game\\godot", server = root + L"\\game\\dbg\\server.exe";
    if (GetFileAttributesW((project + L"\\project.godot").c_str()) == INVALID_FILE_ATTRIBUTES) return fail(L"game\\godot 폴더가 없습니다. 이 exe는 작업 폴더 안에 두어야 합니다.");
    if (GetFileAttributesW(server.c_str()) == INVALID_FILE_ATTRIBUTES) return fail(L"game\\dbg\\server.exe가 없습니다. DEBUG 빌드를 다시 해 주세요.");
    if (!SearchPathW(nullptr, L"godot.exe", nullptr, 4096, engine, nullptr)) return fail(L"Godot을 찾지 못했습니다. godot이 설치되어 있어야 합니다.");
    SetEnvironmentVariableW(L"SHIP_SERVER", server.c_str());
    std::wstring cmd = L"\"" + std::wstring(engine) + L"\" --path \"" + project + L"\"";
    if (argc > 1) cmd += L" --";
    for (int i = 1; i < argc; i++) cmd += L" \"" + std::wstring(argv[i]) + L"\"";

    // closing this window also ends the game and its server
    HANDLE job = CreateJobObjectW(nullptr, nullptr); JOBOBJECT_EXTENDED_LIMIT_INFORMATION li{}; li.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
    SetInformationJobObject(job, JobObjectExtendedLimitInformation, &li, sizeof li);
    SECURITY_ATTRIBUTES sa{sizeof sa, nullptr, TRUE}; HANDLE rd, wr; if (!CreatePipe(&rd, &wr, &sa, 0)) return 1;
    SetHandleInformation(rd, HANDLE_FLAG_INHERIT, 0);
    STARTUPINFOW si{}; si.cb = sizeof si; si.dwFlags = STARTF_USESTDHANDLES; si.hStdOutput = si.hStdError = wr; PROCESS_INFORMATION pi{};
    if (!CreateProcessW(engine, cmd.data(), nullptr, nullptr, TRUE, CREATE_SUSPENDED, nullptr, project.c_str(), &si, &pi)) return fail(L"Godot을 실행하지 못했습니다.");
    AssignProcessToJobObject(job, pi.hProcess); ResumeThread(pi.hThread); CloseHandle(wr);

    FILE* log = _wfopen((root + L"\\debug.log").c_str(), L"wb"); std::string all; char b[4096]; DWORD n;
    printf("DEBUG 실행. 로그는 debug.log에도 저장됩니다. 이 창을 닫으면 게임도 꺼집니다.\n\n"); fflush(stdout);
    while (ReadFile(rd, b, sizeof b, &n, nullptr) && n) { fwrite(b, 1, n, stdout); fflush(stdout); if (log) { fwrite(b, 1, n, log); fflush(log); } all.append(b, n); if (all.size() > 1 << 20) all.erase(0, 1 << 19); }
    if (log) fclose(log);
    DWORD code = 0; WaitForSingleObject(pi.hProcess, INFINITE); GetExitCodeProcess(pi.hProcess, &code);
    bool bad = code != 0 || all.find("SCRIPT ERROR") != std::string::npos;
    if (bad && argc == 1) { printf("\n오류가 있었습니다 (종료 코드 %lu). Enter를 누르면 닫힙니다.\n", code); getchar(); }
    return int(code);
}
