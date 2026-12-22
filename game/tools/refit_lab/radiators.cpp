// a cruiser that fires and burns without pause: how long until it shuts down, by radiator panels lost
#include "world.h"
#include <cstdio>
#include <fstream>
#include <sstream>
int main(){ std::ifstream f("game/data/spine.ship"); std::stringstream q; q<<f.rdbuf(); for(int big=0;big<2;big++) for(int lost:{0,1,2,4}){ auto D=Design::parse(q.str()+(big?"param rad_w 9e9\nparam heat_j 2e11\n":"")); auto T=std::make_shared<Design>(*D); World w(3); Ship&s=*w.find(w.spawn("a",D,{},{1,0,0})); int e=w.spawn("e",T,{3e4,3e3,0},{0,1,0}); DamageResult r; int n=0; for(auto&m:D->modules)if(m.type==Mod::Radiator&&n<lost){n++;for(int i:m.cells)s.hull.damageCell(i,1e9,r);} s.hull.refresh(r); s.in.radar=s.in.weaponsFree=true; s.in.target=e; s.in.throttle=1; s.in.aim={1,0,0}; double t=-1,peak=0; for(int k=0;k<60*300;k++){ Ship&o=*w.find(e); o.pos=s.pos+V3{3e4,3e3,0}; o.vel=s.vel; o.alive=true; o.hull=Hull(T); s.ammo=400; w.step(); peak=std::max(peak,s.h()); if(s.hot){t=k/60.;break;} } printf("%s radiator, %d of 4 lost: %s %.0f s, heat reached %.0f%%\n",big?"large ":"normal",lost,t<0?"never shuts down in":"shuts down after",t<0?300:t,peak*100);} }
