#include "botw.h"
#include "mobs.h"
#include "lists.h"
/* The mod menu: a menu on the main screen. mobs.h and lists.h are written by build.py (mobs.txt, lists.py).
   c_pad: reads the buttons first and keeps them from the game while the menu is open.  c_frame: the menu, and everything it does.
   cheats.h: what the switches and numbers do in the game.  menu.h: the pages. */
enum { A=1,B=2,X=4,Y=8,L3=16,R3=32,R=128,LEFT=1<<12,UP=1<<13,RIGHT=1<<14,DOWN=1<<15 };
#define STICKS 0x0f0000ull                                     /* left stick as buttons */
static volatile u32 open,toggle,down,held,mute,pulse,stand,ducked,alive,uiframe; static u32 prev;
static const int MANY[5]={1,2,3,5,10};
typedef struct { const Mob*m; int n,i; f32 x,y,z,fx,fz; } Job; static Job job; static volatile const Mob* want; static volatile int wantn;

/* ---- driving: the mod Fastback Car says at CAR whether Link sits in it, and how fast it goes. W speeds up, S brakes, Shift only gets out once it stands, E and Space do nothing ---- */
#define CAR (MAIN+0x1e97b00+28*8)
#define ZR 512ull
static volatile int flying; static volatile u32 fly_b;          /* flying (cheats.h): Link's own controls rest, the buttons held are in fly_b, the stick in CAR+8 */
static void driving(u8*t){
    u64 b=AT(u64,t,8); s32 ly=AT(s32,t,20); f32 v=AT(f32,CAR,4); int moving=v>1.f||v<-1.f; if(v<4.f) AT(s32,t,16)=0;          /* slow: with the stick to the side the game would spin the vehicle on the spot and it never gets going. The car reads it from CAR+8 to turn its front wheels */
    u64 n=b&~(u64)(A|B|X);
    if(ly>9000) n|=A; if(ly<-9000&&v>1.f) n|=B; if((b&B)&&!moving&&ly>-9000) n|=B;
    if(b&ZR){ AT(s32,t,16)=0; n&=~((1ull<<16)|(1ull<<18)); }          /* aiming: no steering */
    AT(u64,t,8)=n;
}
/* Savage Wind has a rule for riding with the keyboard: W together with A or D only steers, the W is thrown away; S with A or D steers at 40 % (horse_keyboard_stick in its runtime/hle/input.c).
   Good for horses, but a car would stop in every bend and never start with its wheels turned. It knows 'he is riding' by the place this call of the horse's camera comes from.
   In the car the call comes from here instead; on a horse it goes on as if this function did not exist */
u64 c_ridecam(u64 out){
    if(!AT(u32,CAR,0)) __attribute__((musttail)) return FN(u64,0xd57fe0,u64)(out);
    u64 r=FN(u64,0xd57fe0,u64)(out); __asm__ volatile("":"+r"(r)); return r;          /* the empty line keeps the compiler from leaving this function out of the way back */
}
/* ---- buttons: state = {number, buttons, left x y, right x y, ...}, 40 bytes each, newest first ---- */
static s32 pads(s32 n,u8*s,u32 who){                           /* who: which controller is being read */
    if(n<=0) return n;
    u64 b=AT(u64,s,8); s32 lx=AT(s32,s,16),ly=AT(s32,s,20); u32 q=(u32)b&0xffff; int can=alive;
    if(ly>17000) q|=UP; if(ly<-17000) q|=DOWN; if(lx>17000) q|=RIGHT; if(lx<-17000) q|=LEFT;
    { static int idle; static u32 used; if(lx||ly||(b&0xffff)){ idle=0; used=who; fly_b=(u32)b; AT(s32,CAR,8)=b&ZR?0:lx; AT(s32,CAR,12)=ly; } else if(who==used||++idle>60){ fly_b=0; AT(s32,CAR,8)=0; AT(s32,CAR,12)=0; } }          /* for the car: the stick as it really is. The game asks five controllers in turn; the unused ones say 0 and must not wipe it out, but the one in use counts at once when it is let go */
    u32 e=q&~prev; prev=q; held=q; down|=e; BOX[25]=q;
    if(e&L3) ducked=!(b&(R|R3))&&!open&&!mute;                /* Ctrl alone reached the game first: Link crouches */
    int combo=(b&L3)&&(b&(R|R3)); if(combo&&(e&(L3|R|R3))&&(can||open)){ toggle=1; mute=1; if(ducked){ ducked=0; stand=1; } }
    if(mute&&!open&&!toggle&&!(b&0xffff)) mute=0;
    for(s32 i=0;i<n&&i<16;i++){
        u8*t=s+40*i;
        if(pulse) { AT(u64,t,8)=(AT(u64,t,8)&~(0xffffull|STICKS))|L3; AT(s32,t,16)=AT(s32,t,20)=0; }          /* presses Ctrl once more, so that he stands up again */
        else if(open||mute){ AT(u64,t,8)&=~(0xffffull|STICKS); AT(s32,t,16)=0; AT(s32,t,20)=0; }
        else { if(AT(u64,t,8)&L3) AT(u64,t,8)&=~(u64)(R|R3); if(AT(u32,CAR,0)) driving(t); else if(flying){ AT(u64,t,8)&=~((u64)(X|B)|STICKS); AT(s32,t,16)=AT(s32,t,20)=0; } }
    }
    return n;
}
#define PAD(k,f) s32 c_pad##k(u8*s,s32 n,const u32*id){ return pads(FN(s32,f,u8*,s32,const u32*)(s,n,id),s,k<<16|(*id&0xffff)); }
PAD(0,0x15a0b10) PAD(1,0x15a0b20) PAD(2,0x15a0b30) PAD(3,0x15a0b40) PAD(4,0x15a0b50)

/* ---- creating ---- */
typedef struct { u64 vt,none; u8 list[0xc8]; } Params;
static f32 angle(f32 x,f32 z){                                 /* direction as an angle: 0 = +z, a quarter turn = +x */
    f32 a=x<0?-x:x,b=z<0?-z:z,hi=a>b?a:b,lo=a>b?b:a,q=hi>0?lo/hi:0,s=q*q,r=((-.0464964749f*s+.15931422f)*s-.327622764f)*s*q+q; if(a>b) r=1.57079637f-r; if(z<0) r=3.14159274f-r; return x<0?-r:r;
}
static void create(const Mob*m,f32*at,f32 fx,f32 fz){
    Params p; p.vt=AT(u64,MAIN,0x1d664b0)+0x10; p.none=0; FN(void,0x112615c,void*)(p.list);
    Str k=str("@P"); FN(void,0x1126168,void*,void*,Str*,s32,s32)(p.list,at,&k,12,4);
    f32 turn[3]={0,angle(fz,-fx),0}; Str d=str("@R"); if(m->vehicle) FN(void,0x1126168,void*,void*,Str*,s32,s32)(p.list,turn,&d,12,4);          /* vehicles: the driver's door towards Link */
    static const char*const E[3]={"EquipItem1","EquipItem2","EquipItem3"};
    for(int i=0;i<3&&m->gear[i];i++){ Str a=str(E[i]),v=str(m->gear[i]); FN(void,0x589948,void*,Str*,Str*)(p.list,&v,&a); }
    u64 heap=AT(u64,AT(u64,AT(u64,MAIN,0x1d66558),0),0x28); u64 who=AT(u64,AT(u64,MAIN,0x1d66550),0);
    u32 r=FN(u32,0x1535b10,u64,const char*,u64,u64,Params*,u64,u32)(who,m->actor,heap,0,&p,0,1); (void)r;
}
static void work(void){
    static f32 t[3]={0,0,1}; tick(t); if(!alive){ job.m=0; want=0; return; }
    u64 p=player(); if(!p) return; f32*M=(f32*)(p+0x398);
    if(want&&!job.m){ f32 fx=M[2],fz=M[10],l=fx*fx+fz*fz; if(l<.01f){ fx=0; fz=1; } job=(Job){(const Mob*)want,wantn,0,M[3],M[7],M[11],fx,fz}; want=0; t[0]=99; }
    if(job.m&&t[0]>4){ t[0]=0;
        int i=job.i,k=(i+1)/2*(i&1?1:-1); f32 d=job.m->far,s=k*(d>13?6.f:2.2f); f32 at[3]={job.x+job.fx*d+job.fz*s,job.y+1.2f,job.z+job.fz*d-job.fx*s}; create(job.m,at,job.fx,job.fz); if(++job.i>=job.n) job.m=0;
    }
}

#include "cheats.h"
#include "menu.h"
