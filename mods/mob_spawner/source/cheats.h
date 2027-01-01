/* What the switches, numbers and actions of the menu do in the game. All of it runs in c_frame, except hurt, c_speed, c_gate and c_sky, which the game calls. */
static int no_damage,stamina_free,no_wear,arrows_free,one_hit,clock_stop,weather_k; static f32 speed_k=1; static const char*note; static f32 note_t[3]={0,0,1};
static void say(const char*s){ note=s; note_t[0]=0; }
#define VT(o,v,R_,...) ((R_(*)(__VA_ARGS__))AT(u64,AT(u64,o,0),v))
#define INFO AT(u64,MAIN,0x1e13ed0)
#define FLAGS AT(u64,AT(u64,MAIN,0x1d66478),0)                 /* the game's memories (rupees and so on) */
static int starts(const char*a,const char*b){ if((u64)a<MAIN) return 0; while(*b) if(*a++!=*b++) return 0; return 1; }
static s32* life_of(u64 actor){ return actor?VT(actor,0x2b8,s32*,u64)(actor):0; }

/* ---- being hurt: every actor's damage goes through one entry (+0x78) of its damage table. m = the actor's damage: +0x18 the actor; life = its health ---- */
static u32 hurt(u64 m,s32*life){
    u64 a=AT(u64,m,0x18); const char*n=a?AT(const char*,a,0x10):0;
    if(no_wear&&starts(n,"Weapon_")){ FN(void,0xb952a4,u64)(m); return 0; }          /* forgets the hit. b899c8 is for Link's bigger object: on a weapon it writes past the end */
    if(one_hit&&life&&*life>1&&starts(n,"Enemy_")&&VT(m,0x20,s32,u64)(m)>0) *life=1;
    return FN(u32,0xb952b8,u64,s32*)(m,life);
}
static struct { int on,hold,tries; f32 x,y,z,a; f32 t[3]; } tp;
static u32 hurt_link(u64 m,s32*life){ BOX[28]++; if(no_damage||tp.on){ FN(void,0xb899c8,u64)(m); return 0; } return FN(u32,0xcc4c3c,u64,s32*)(m,life); }
static void tables(void){                                      /* puts the two routines into the game's tables, once */
    static const u32 T[7]={0x1bc3370,0x1bc57d0,0x1c3c268,0x1c3d2d8,0x1c3fd10,0x1cbace8,0x1cbb770}; static int done; if(done) return; done=1;
    for(int i=0;i<7;i++) if(AT(u64,MAIN,T[i])==MAIN+0xb952b8) AT(u64,MAIN,T[i])=(u64)hurt;
    if(AT(u64,MAIN,0x1cd7848)==MAIN+0xcc4c3c) AT(u64,MAIN,0x1cd7848)=(u64)hurt_link;
}
static void arrows(void){                                      /* puts back every arrow that left the quiver since the last frame */
    static struct { const Item*i; s32 n; } A[8]; int k=0; for(Item*i=item_next(0);i&&k<8;i=item_next(i)) if(i->type==T_ARROW){ if(arrows_free&&A[k].i==i&&i->value<A[k].n&&i->value>=A[k].n-5) i->value=A[k].n; A[k].i=i; A[k].n=i->value; k++; } for(;k<8;k++) A[k].i=0;
}
f32 c_speed(u64 p,u32 k){ return FN(f32,0xce9810,u64,u32)(p,k)*speed_k; }

/* ---- Link's numbers ---- */
static int hearts(void){ return FN(s32,0xcc7118,u64)(INFO)/4; }
static void fill_hearts(void){ FN(void,0xcc73c4,u64)(INFO); }
static int refill;                                            /* frames left in which the hearts are filled: the new number of hearts is known to the game a moment later */
static void set_hearts(int n){ if(n<3) n=3; if(n>30) n=30; int up=n>hearts(); FN(void,0xcc70e4,u64,s32)(INFO,n*4); s32*l=life_of(player()); if(up) refill=12; else if(l&&*l>n*4) *l=n*4; }
static int stamina(void){ return (int)(FN(f32,0xcc74a8,u64)(INFO)+.5f); }                                        /* 1000 = one wheel */
static void fill_stamina(void){ FN(void,0xcc7410,u64,f32)(INFO,FN(f32,0xcc74e8,u64)(INFO)); }
static void set_stamina(int n){ if(n<1000) n=1000; if(n>3000) n=3000; FN(void,0xcc7474,u64,f32)(INFO,(f32)n); u64 p=player(),x=p?VT(p,0x408,u64,u64)(p):0; if(x) VT(x,0x110,void,u64)(x); fill_stamina(); }
static int rupees(void){ s32 v=0; Str k=str("CurrentRupee"); u64 g=FLAGS; if(g) FN(u32,0x1137684,u64,s32*,Str*,u32,u32)(AT(u64,AT(u64,g,0xbe0),0),&v,&k,AT(u8,g,0xbe8),1); return v; }
static void add_rupees(int n){ int h=rupees(); if(h+n>999999) n=999999-h; if(h+n<0) n=-h; Str k=str("CurrentRupee"); if(FLAGS&&n) FN(void,0x112dd68,u64,s32,Str*)(FLAGS,n,&k); }

/* ---- items ---- */
typedef struct { u32 kind; s32 value; } Bonus;
static int take(const char*name,int value,const Bonus*b){
    u64 m=pouch(); Str s=str(name); if(!m) return 0; if(!(FN(u32,0xbe21e0,Str*)(&s)&1)) return 0; FN(void,0xd921bc,u64,Str*,s32,const Bonus*)(m,&s,value,b); return 1;
}

/* ---- the clock and the weather ---- */
static u64 world(int i){ u64 w=AT(u64,MAIN,0x1e57580),l=w?AT(u64,w,0x5c8):0; return l?AT(u64,l,8*i):0; }         /* 0 clock: +0xb8 time in degrees (15 = one hour), +0xc0 new time, +0xc8 towards the blood moon; 3 weather: +0x2a what is planned, 20 regions x 18 */
static f32 stopped;
static void set_time(f32 hour){ u64 c=world(0); if(c){ AT(f32,c,0xc0)=hour*15.f; stopped=hour*15.f; } }
static f32 moon[3]={0,0,1}; static int moon_on;
static void blood_moon(void){ if(!world(0)) return; set_time(23.9f); moon_on=1; moon[0]=0; }          /* first night, then the game's own cutscene (Demo011_0), which also brings the monsters back */
static void moon_step(void){ if(!moon_on) return; tick(moon); if(moon[0]>45){ moon_on=0; FN(void,0x1425c5c,void)(); } }
static const signed char W[10]={-1,0,1,2,3,4,5,6,7,8};
u32 c_sky(u64 w){ u32 r=FN(u32,0x14315d4,u64)(w); return weather_k?(r&~0xffu)|(u32)W[weather_k]:r; }          /* the weather that a place forces, 0xff = none: here the chosen one */
static void weather(void){                                     /* the same for the forecast */
    static u8 old[360]; static int was; u64 c=world(3); if(!c){ was=0; return; } u8*p=(u8*)c+0x2a;
    if(weather_k&&!was) for(int i=0;i<360;i++) old[i]=p[i];
    if(weather_k) for(int i=0;i<360;i++) p[i]=(u8)W[weather_k]; else if(was) for(int i=0;i<360;i++) p[i]=old[i];
    was=weather_k;
}

/* ---- teleporting: Link is held at the place until the ground is there, then let go. If he falls through, he is held again ---- */
static f32 from[4]; static int have_from; static volatile u32 waiting;
/* the game's question: must everything stop because the land around Link is not loaded? While teleporting the answer is no (the game would never go on, as Link could not be held), but it tells when the land is there */
u32 c_gate(u64 m){ u32 r=FN(u32,0x10b7a40,u64)(m)&1; waiting=r; return tp.on?0:r; }
static int in_field(void){ u64 w=AT(u64,MAIN,0x1e57580); return w&&AT(u32,w,0x6b8)==1; }
static f32 facing(void){ f32*M=link_place(); return M?angle(M[2],M[10]):0; }
static void here(f32*o){ f32*M=link_place(); if(M){ o[0]=M[3]; o[1]=M[7]; o[2]=M[11]; o[3]=facing(); } }
static f32 sine(f32 x){ while(x>3.14159265f) x-=6.2831853f; while(x<-3.14159265f) x+=6.2831853f; f32 s=x*x; return x*(1-s/6*(1-s/20*(1-s/42*(1-s/72*(1-s/110))))); }
static int go(const f32*o){
    if(!in_field()){ say("Leave the shrine first"); return 0; }
    if(AT(u32,CAR,0)){ say("Get out of the car first"); return 0; }
    f32 h[4]; here(h); for(int i=0;i<4;i++) from[i]=h[i]; have_from=1; tp.x=o[0]; tp.y=o[1]; tp.z=o[2]; tp.a=o[3]; tp.on=tp.hold=1; tp.tries=0; tp.t[0]=0; tp.t[1]=0; tp.t[2]=1; return 1;
}
static void travel(u64 p){
    { s32*l=life_of(p); BOX[27]=l?*l:0; } BOX[29]=(u64)tp.on|(u64)tp.hold<<8|(u64)tp.tries<<16; if(!tp.on) return; tick(tp.t); f32*L=(f32*)(p+0x398);
    if(tp.hold){
        u64 k=FN(u64,0x1530fd8,u64)(p),b=k?AT(u64,k,8):0; if(!b) return; f32 s=sine(tp.a),c=sine(tp.a+1.57079633f); f32 M[12]={c,0,s,tp.x,0,1,0,tp.y+.3f,-s,0,c,tp.z},v[3]={0,0,0};
        FN(void,0x12d3d24,u64,const f32*,u32)(b,M,1); FN(void,0x12d3210,u64,const f32*,f32)(b,v,1.1920929e-07f); AT(f32,p,0x860)=tp.y;          /* 0x860: where his fall began */
        if(tp.t[0]>30&&(!waiting||tp.t[0]>450)){ f32 x=L[3]-tp.x,z=L[11]-tp.z; if(x*x+z*z>400){ tp.on=0; say("Get off first"); return; } tp.hold=0; tp.t[0]=0; }
    }
    else if(L[7]<tp.y-2.5f){ if(++tp.tries>14){ if(tp.tries>90){ tp.on=0; return; } say("The ground did not load: going back"); tp.x=from[0]; tp.y=from[1]; tp.z=from[2]; tp.a=from[3]; } tp.hold=1; tp.t[0]=0; }
    else if(tp.t[0]>30){ tp.on=0; AT(f32,p,0x860)=L[7]; }
}

/* ---- flying: Link's body is moved by the program. W A S D go where the camera looks, Space up, Shift down. fly: walls stop him; noclip: nothing does ---- */
static int fly,noclip,fly_i=1,soft; static const f32 FLYS[6]={6,14,30,60,120,250}; static const char*const FLYN[6]={"Slow","Normal","Fast","Very fast","Super fast","Crazy fast"};
/* is there something solid between two points? The game's own line test, used as in its vehicle (5cb5c0) */
static int blocked(u64 p,const f32*a,f32 x,f32 y,f32 z){
    u64 k=AT(u64,p,0x578); if(!k) return 0; u8 ray[0x120] __attribute__((aligned(16))); u64 r=(u64)ray; f32 from_[3]={a[0],a[1],a[2]},to[3]={a[0]+x,a[1]+y,a[2]+z}; for(int i=0;i<0x120;i++) ray[i]=0;
    FN(void,0x1306b24,u64,u64,u32)(r,AT(u64,k,0x188),15); AT(u32,r,0x74)=2; static const u8 KIND[8]={0,2,7,8,9,10,12,1}; for(int i=0;i<8;i++) FN(void,0x13052e4,u64,u32)(r,KIND[i]);          /* things, ground objects, invisible walls, three sorts of ground, trees, small things */
    FN(void,0x13054d0,u64,const f32*,const f32*)(r,from_,to); FN(u32,0x1306b80,u64,u32)(r,0); int hit=AT(u8,r,0x30)!=0; FN(void,0x1306b58,u64)(r); return hit;
}
static void fly_step(u64 p){
    static f32 at[3],yaw; static int was; f32*L=(f32*)(p+0x398); int on=fly||noclip;
    if(on&&AT(u32,CAR,0)){ fly=noclip=on=0; say("Get out of the car first"); } if(tp.on){ was=0; flying=0; return; }
    if(!on){ if(was){ soft=1; was=0; } flying=0;
        if(soft){ static f32 y; f32 d=L[7]-y; y=L[7]; AT(f32,p,0x860)=AT(f32,p,0x20d0)=y; soft=d<.002f&&d>-.002f?soft+1:soft>1?soft-1:1; if(soft>30) soft=0; } return; }          /* after flying he lands without getting hurt, from any height */
    u64 k=FN(u64,0x1530fd8,u64)(p),b=k?AT(u64,k,8):0,cam=AT(u64,p,0x2b8); if(!b||!cam) return; f32 h=AT(f32,AT(u64,AT(u64,MAIN,0x1d66ab0),0),0x64); if(!(h>0)) return; if(h>.1f) h=.1f;
    if(!was){ for(int i=0;i<3;i++) at[i]=L[3+4*i]; yaw=angle(L[2],L[10]); was=1; } flying=!open;
    f32*e=(f32*)(cam+0x5b0),f[3]={e[3]-e[0],e[4]-e[1],e[5]-e[2]},x=open?0:AT(s32,CAR,8)/32767.f,y=open?0:AT(s32,CAR,12)/32767.f; u32 q=open?0:fly_b; f32 n=f[0]*f[0]+f[2]*f[2],n3=n+f[1]*f[1]; if(n<1e-6f) return;
    __asm__("fsqrt %s0,%s0":"+w"(n)); __asm__("fsqrt %s0,%s0":"+w"(n3)); f32 up=(q&X?1.f:0)-(q&B?1.f:0),s=FLYS[fly_i],v[3]={(f[0]/n3*y-f[2]/n*x)*s,(f[1]/n3*y+up)*s,(f[2]/n3*y+f[0]/n*x)*s};
    { f32 d=0; for(int i=0;i<3;i++){ f32 w=L[3+4*i]-at[i]; d+=w*w; } if(d>900) for(int i=0;i<3;i++) at[i]=L[3+4*i]; }          /* the game took him elsewhere: go on from there */
    if(!noclip) for(int i=0;i<3;i++){ f32 d=v[i]*h; if(d==0) continue; f32 g=d>0?1:-1; int hit=0;          /* each direction by itself, so that he slides along a wall */
        if(i==1){ f32 o[3]={at[0],at[1]+.9f,at[2]}; hit=blocked(p,o,0,d+g*(g>0?1.f:.95f),0); } else for(int l=0;l<2&&!hit;l++){ f32 o[3]={at[0],at[1]+(l?1.4f:.35f),at[2]}; hit=blocked(p,o,i==0?d+g*.4f:0,0,i==2?d+g*.4f:0); }
        if(hit) v[i]=0; }
    for(int i=0;i<3;i++) at[i]+=v[i]*h; if(x!=0||y!=0) yaw=angle(f[0],f[2]);
    f32 a=sine(yaw),c=sine(yaw+1.57079633f),M[12]={c,0,a,at[0],0,1,0,at[1],-a,0,c,at[2]},no[3]={0,0,0}; FN(void,0x12d3d24,u64,const f32*,u32)(b,M,1); FN(void,0x12d3210,u64,const f32*,f32)(b,no,1.1920929e-07f); AT(f32,p,0x860)=AT(f32,p,0x20d0)=at[1];
}

/* ---- every frame while playing ---- */
static void cheats(void){
    tables(); u64 p=player(); if(!p||!INFO) return; travel(p); fly_step(p); weather(); arrows(); u64 c=world(0);
    if(c){ moon_step(); if(!clock_stop) stopped=AT(f32,c,0xb8); else if(AT(f32,c,0xc0)<0) AT(f32,c,0xb8)=stopped; }
    if(no_damage||refill){ fill_hearts(); if(refill) refill--; }
    if(stamina_free) fill_stamina();
    static u64 who[3]; static s32 best[3];
    for(u32 i=0;i<3;i++){ u64 a=no_wear?equipment(i):0; s32*l=life_of(a); if(!l){ who[i]=0; continue; } if(who[i]!=a||*l>best[i]){ who[i]=a; best[i]=*l; } else if(*l<best[i]&&*l>0) *l=best[i]; }          /* bows wear by shooting, not by being hit. At 0 it is already going away (burnt): never bring it back, the game crashes */
}
