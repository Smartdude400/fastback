#include "botw.h"
#include "car.h"
/* The Fastback: keeps the car flat in turns, rolls and steers the wheels, turns the steering wheel and swings the door.
   It rides on the game's own vehicle; other vehicles are left alone. car.h is written by build.py from data/motions.npz.
   v = the vehicle: +0xbb8 its body, +0x4e0 its model. Axes: x left, y up, z forward */
#define NAME "GameROMFastback"
typedef struct { f32 x,y,z; } V;
static int remember(u64 v); static volatile u32 inside; static int in_shrine(void);
static f32 D[64] __attribute__((aligned(16)));                                              /* for tests: BOX[31]. 40 and 41 hold the car's address */
static inline f32 dot(V a,V b){ return a.x*b.x+a.y*b.y+a.z*b.z; }
static inline f32 lim(f32 x,f32 a,f32 b){ return x<a?a:x>b?b:x; }
#define FN2(o,v,R_,...) ((R_(*)(__VA_ARGS__))AT(u64,AT(u64,o,0),v))
static f32 step_time(void){ return AT(f32,AT(u64,AT(u64,MAIN,0x1d66ab0),0),0x64); }
static void sincos_(f32 a,f32*s,f32*c){ while(a>3.14159265f) a-=6.2831853f; while(a<-3.14159265f) a+=6.2831853f; f32 h=a*.5f,q=h*h,u=h*(1-q/6*(1-q/20*(1-q/42*(1-q/72)))),v=1-q/2*(1-q/12*(1-q/30*(1-q/56))); *s=2*u*v; *c=v*v-u*u; }
static int is_car(u64 v){ const char*n=AT(const char*,v,0x10); return (u64)n>MAIN&&same(n,NAME); }
static u64 model(u64 v){ u64 l=AT(u64,v,0x4e0); if(!l||!(l=AT(u64,l,0x40))||!(l=AT(u64,l,0))) return 0; return AT(u64,l,0); }
static f32 tilt,high=LIFT;                                     /* the visible car: turned and lifted so that all four wheels touch the ground */
static void bone(u64 m,u32 i,const f32*t){ f32 s=tilt*(1-tilt*tilt/6),c=1-tilt*tilt*.5f,o[12]; for(int k=0;k<4;k++){ o[k]=t[k]; o[4+k]=c*t[4+k]-s*t[8+k]; o[8+k]=s*t[4+k]+c*t[8+k]; } o[7]+=high; FN2(m,0x50,void,u64,const f32*,u32)(m,o,i); }
static void stand(u64 v,f32 h){                                /* from the two wheels the game really rolls on */
    u64 f=FN(u64,0x1531308,u64,const char*,const char*)(v,"Body","MotorcycleFrontWheel"),r=FN(u64,0x1531308,u64,const char*,const char*)(v,"Body","MotorcycleRearWheel"); if(!f||!r) return;
    f32 F[12],G[12],*C=(f32*)(v+0x398); FN(void,0x12d3fa8,u64,f32*)(f,F); FN(void,0x12d3fa8,u64,f32*)(r,G); V a={F[3]-C[3],F[7]-C[7],F[11]-C[11]},b={G[3]-C[3],G[7]-C[7],G[11]-C[11]},cu={C[1],C[5],C[9]},cf={C[2],C[6],C[10]};
    f32 ya=dot(a,cu)-BALL_F,za=dot(a,cf),yb=dot(b,cu)-BALL_R,zb=dot(b,cf),d=za-zb; D[32]=ya; D[33]=za; D[34]=yb; D[35]=zb; if(d<.5f) return; f32 k=(ya-yb)/d; tilt+=(lim(-k,-.2f,.2f)-tilt)*lim(h*15,0,1); high+=(lim(ya-k*za,-.3f,.4f)-high)*lim(h*15,0,1); D[36]=tilt; D[37]=high;
}
static f32 curve(const f32*k,int n,f32 t){ if(t<=0) return k[0]; int i=(int)t; if(i>=n-1) return k[n-1]; return k[i]+(k[i+1]-k[i])*(t-i); }
#define REAR_AXLE 1.357f                                       /* the car swings around its rear axle, so many metres behind its middle */
static f32 roll_f,roll_r,steer,turn_s,door,door_t[3]={0,0,1}; static int door_k;
/* getting out: the game drops Link inside the car and the car pushes him to either side. Hold him where the move ends, beside the door */
static void put_out(u64 v,u64 p){
    u64 k=FN(u64,0x1530fd8,u64)(p),b=k?AT(u64,k,8):0; D[23]=k!=0; D[24]=b!=0; if(!b) return; f32*C=(f32*)(v+0x398),*L=(f32*)(p+0x398),M[12]; for(int i=0;i<12;i++) M[i]=C[i];
    M[3]=C[3]+C[0]*OUT_X+C[2]*OUT_Z; M[7]=door_t[0]<3?C[7]+C[4]*OUT_X+C[6]*OUT_Z+.10f:L[7]; M[11]=C[11]+C[8]*OUT_X+C[10]*OUT_Z; FN(void,0x12d3d24,u64,const f32*,u32)(b,M,1); D[22]++;
}
static void doors(u64 v){                                       /* follows Link's own move: getting in or getting out */
    u64 p=player(); if(!p) return; u64 as=AT(u64,p,0x560),e=as?FN(u64,0x14a0040,u64,u32,u32)(as,0,0):0; const char*n=e?AT(const char*,e,8):0; int k=0;
    if(same(n,"RideonWaitHorse")||same(n,"RideonAboveHorse")||same(n,"RideonRunHorse")) k=1; else if(same(n,"DismountHorse")) k=2;
    D[30]=k; if(k!=door_k){ door_k=k; door_t[0]=door_t[1]=0; } if(!k){ door=0; return; } tick(door_t); door=k==1?curve(DOOR_IN,DOOR_IN_N,door_t[0]):curve(DOOR_OUT,DOOR_OUT_N,door_t[0]); if(k==2) put_out(v,p);
}
static void parts(u64 v,f32 speed,f32 h){
    u64 m=model(v); if(!m) return; stand(v,h); static const f32 ONE[12]={1,0,0,0, 0,1,0,0, 0,0,1,0}; bone(m,BONE_BODY,ONE); f32 s,c,sa,ca; roll_f+=speed*h/FRONT_R; roll_r+=speed*h/REAR_R; if(roll_f>6.2831853f) roll_f-=6.2831853f; if(roll_f<-6.2831853f) roll_f+=6.2831853f; if(roll_r>6.2831853f) roll_r-=6.2831853f; if(roll_r<-6.2831853f) roll_r+=6.2831853f;
    sincos_(steer,&sa,&ca); sincos_(roll_f,&s,&c);            /* turned about y (steering), then rolled about x */
    for(int i=0;i<2;i++){ f32 w[12]={ca,sa*s,sa*c,AT_W[i][0], 0,c,-s,AT_W[i][1], -sa,ca*s,ca*c,AT_W[i][2]}; bone(m,BONE_W[i],w); }
    sincos_(roll_r,&s,&c); for(int i=2;i<4;i++){ f32 w[12]={1,0,0,AT_W[i][0], 0,c,-s,AT_W[i][1], 0,s,c,AT_W[i][2]}; bone(m,BONE_W[i],w); }
    sincos_(-door*.01745329f,&s,&c); f32 d[12]={c,0,s,AT_DOOR[0], 0,1,0,AT_DOOR[1], -s,0,c,AT_DOOR[2]}; bone(m,BONE_DOOR,d);
    sincos_(steer*WHEEL_TURNS,&s,&c); f32 y=AXIS_Y,z=AXIS_Z,q=1-c; f32 t[12]={c,-z*s,y*s,AT_STEER[0], z*s,c+y*y*q,y*z*q,AT_STEER[1], -y*s,y*z*q,c+z*z*q,AT_STEER[2]}; bone(m,BONE_STEER,t);
}
void c_step(u64 v){
    FN(void,0x5cabbc,u64)(v); D[0]++; if(!is_car(v)) return; D[1]++; if(!remember(v)&&inside) return;          /* Link drives another one: the steering below belongs to that one */ { f32*L=link_place(),*C=(f32*)(v+0x398); if(L){ f32 x=L[3]-C[3],y=L[7]-C[7],z=L[11]-C[11]; if(x*x+y*y+z*z<64) AT(u64,D,160)=v; } }          /* for tests: the car beside Link */ u64 b=AT(u64,v,0xbb8); if(!b) return;
    f32 M[12]; FN(void,0x12d3fa8,u64,f32*)(b,M); V left={M[0],M[4],M[8]},up={M[1],M[5],M[9]},fwd={M[2],M[6],M[10]},vel,w; FN(void,0x12d4c5c,u64,V*)(b,&vel); FN(void,0x12d4cc8,u64,V*)(b,&w); f32 h=step_time(),speed=dot(vel,fwd);
    /* what the driver does, straight from the stick: nothing of it is left over when he lets go */
    int mine=AT(u32,BOX,28*8)!=0; f32 raw=mine?AT(s32,BOX,28*8+8)/32767.f:0,gas=mine?AT(s32,BOX,28*8+12)/32767.f:0; if(raw<.12f&&raw>-.12f) raw=0; f32 air=vel.y<-3.5f||vel.y>3.5f?.15f:1;
    /* reverse: the game's vehicle has none. S brakes first; once it stands the car is moved backwards at a speed that builds up */
    static f32 back; if(mine&&gas<-.27f&&speed<1.f) back=lim(back+h*R(reverse)*1.2f,0,-gas*R(reverse)); else back=lim(back-h*14,0,R(reverse)); if(!mine||up.y<.6f) back=0; int rev=back>.05f; if(rev) speed=-back;
    /* steering of its own, because this vehicle would turn by leaning. Two parts: the turn that is wanted, and (push) what the game keeps taking away from it */
    f32 st=raw,q=speed<0?-speed:speed; turn_s+=(lim(st*1.45f,-1,1)-turn_s)*lim(h*R(steer_quick)*(st==0?2:1),0,1); if(st==0&&turn_s<.02f&&turn_s>-.02f) turn_s=0;
    f32 rate=q/R(turn_circle),most=R(turn_grip)/(q>1?q:1); if(rate>most) rate=most; static f32 push; f32 yaw=-turn_s*rate*(speed<0?-1:1),now=dot(w,up),d=lim(-left.y*R(flat),-6,6)-dot(w,fwd);
    if(turn_s==0||q<.3f) push=0; else push=lim(push+(yaw-now)*lim(h*12,0,1),-1.6f,1.6f);
    f32 e=(yaw+push-now)*(mine?air:lim(h*14,0,1));
    V n={w.x+fwd.x*d+up.x*e,w.y+fwd.y*d+up.y*e,w.z+fwd.z*d+up.z*e}; FN(u32,SET_SPIN,u64,V*)(b,&n);
    f32 side=dot(vel,left)-now*REAR_AXLE,cut=side*lim(h*R(side_grip)*air,0,1); if(q>.5f&&(cut>.0005f||cut<-.0005f)){ V t={vel.x-left.x*cut,vel.y-left.y*cut,vel.z-left.z*cut}; FN(void,0x12d3210,u64,V*,f32)(b,&t,1.1920929e-07f); }
    /* uphill: the game pulls things on the ground about three times as hard as in real life, so the engine alone would stop a metre up a ramp. With W held the car keeps the speed it came with (keep), never more.
       plate: the moving blocks of the shrine give the tyres no grip at all, the car would stop on them; there it is pushed. start: with the wheels turned the game hardly gets it going */
    { static f32 keep; f32 off=dot(vel,up); int hill_=fwd.y>.04f,plate=in_shrine()&&M[3]>410&&M[3]<414&&M[11]>-27&&M[11]<12,start=turn_s!=0&&speed<4; if(!hill_) keep=speed; if(keep<4) keep=4;
      if((hill_||plate||start)&&up.y>.7f&&off<1.2f&&off>-1.2f&&gas>.27f&&speed>-2){ f32 g=0; if(hill_&&speed<keep) g=lim(29.f*fwd.y*R(hill)*h,0,keep-speed); if(plate&&speed<8&&g<10*h) g=10*h; if(start&&g<6*h) g=6*h;
        if(g>0){ V z; FN(void,0x12d4c5c,u64,V*)(b,&z); z.x+=fwd.x*g; z.y+=fwd.y*g; z.z+=fwd.z*g; FN(void,0x12d3210,u64,V*,f32)(b,&z,1.1920929e-07f); D[39]++; } } }
    if(rev){ V z; FN(void,0x12d4c5c,u64,V*)(b,&z); f32 g=-back-dot(z,fwd); z.x+=fwd.x*g; z.y+=fwd.y*g; z.z+=fwd.z*g; FN(void,0x12d3210,u64,V*,f32)(b,&z,1.1920929e-07f); }
    D[15]=st; D[16]=yaw;
    { u64 p=player(); if(p){ f32*L=(f32*)(p+0x398); u64 as=AT(u64,p,0x560); for(u32 i=0;i<8&&as;i++){ u64 e=FN(u64,0x14a0040,u64,u32,u32)(as,i,0); BOX[20+i]=e?AT(u64,e,8):0; } f32*C=(f32*)(v+0x398); V r={L[3]-C[3],L[7]-C[7],L[11]-C[11]},cl={C[0],C[4],C[8]},cu={C[1],C[5],C[9]},cf={C[2],C[6],C[10]},lf={L[2],L[6],L[10]}; D[17]=dot(r,cl); D[18]=dot(r,cu); D[19]=dot(r,cf); D[20]=dot(lf,cl); D[21]=dot(lf,cf); } }          /* for tests: Link's place and direction, counted from the car */
    D[2]=left.y; D[3]=speed; AT(f32,BOX,28*8+4)=speed; D[4]=dot(w,up); D[5]=AT(f32,v,0xbb0); D[6]=AT(f32,v,0xbb4); D[7]=AT(f32,v,0xe74); D[8]=AT(f32,v,0xe78); D[9]=h; D[10]=up.y; D[11]=dot(w,fwd); D[12]=dot(vel,left);
    f32 a=q>1.5f?yaw*2.715f/speed:-turn_s*.5f; steer+=(lim(a,-.5f,.5f)-steer)*lim(h*8,0,1); D[13]=steer; doors(v); D[14]=door; parts(v,speed,h);
}
/* ---- what is on the screen ---- */
#define PANE_ALPHA 0x59                                        /* how see-through a pane is, with everything in it */
static struct { u64 v; f32 m[12]; u32 used; } seen[4]; static u32 seen_n;
static int remember(u64 v){                                   /* where each car stands, also while it is at rest */
    int k=-1; for(int i=0;i<4;i++) if(seen[i].v==v) k=i; if(k<0){ k=seen_n++&3; seen[k].v=v; } f32*C=(f32*)(v+0x398); for(int i=0;i<12;i++) seen[k].m[i]=C[i]; seen[k].used=1;
    u64 p=player(); if(!p) return 0; f32*L=(f32*)(p+0x398); V r={L[3]-C[3],L[7]-C[7],L[11]-C[11]},cl={C[0],C[4],C[8]},cu={C[1],C[5],C[9]},cf={C[2],C[6],C[10]}; f32 x=dot(r,cl),y=dot(r,cu),z=dot(r,cf); if(x<.3f&&x>-.3f&&z<.35f&&z>-.35f&&y>.8f&&y<1.6f){ inside=12; AT(u32,BOX,28*8)=1; return 1; } return 0;          /* 1: Link sits in this one */
}
static int at_door(void){                                      /* is Link where the driver's door is? */
    u64 p=player(); if(!p) return 0; f32*L=(f32*)(p+0x398);
    for(int i=0;i<4;i++) if(seen[i].used){ f32*C=seen[i].m; V r={L[3]-C[3],L[7]-C[7],L[11]-C[11]},cl={C[0],C[4],C[8]},cf={C[2],C[6],C[10]}; f32 x=dot(r,cl),z=dot(r,cf); if(x>0&&x<3.6f&&z<2.6f&&z>-2.6f&&r.y<2.5f&&r.y>-2.5f) return 1; }
    return 0;
}
static const u16 GET_IN[]={'G','e','t',' ','i','n',0};
u32 c_label(Str*file,Str*label,u64 out){                       /* the word on the button: text 0027 is "Mount" */
    u32 r=FN(u32,0xe84870,Str*,Str*,u64)(file,label,out); D[25]++; if(!same(label->s,"0027")) return r; D[26]++; if(!at_door()) return r;
    struct { const u16*s; u32 n; u32 pad; } t={GET_IN,6,0}; FN(void,0xf6a1b8,u64,const void*)(out,&t); D[27]++; return 0;
}
static void gauge(int in){                                     /* the speed display; its panes are in Mob Spawner's screen file. 24 bars, one for every 3 km/h; the last six are orange */
    static f32 shown,fade,t[3]={0,0,1}; static int last=-1,lit=-1; static u64 scr,box; static u64 bars[24]; tick(t); f32 d=t[0]; t[0]=0; if(d>4) d=4;
    u64 s=screen(37); if(!s||!LAYOUT(s)) return; if(s!=scr){ scr=s; box=pane(s,"N_CarSpeed_00"); BOX[19]=box; char n[]="P_CarBar_00"; for(int i=0;i<24;i++){ n[9]='0'+i/10; n[10]='0'+i%10; bars[i]=box?pane(s,n):0; } last=lit=-1; if(box) show(box,0); }
    if(!box) return; if(!in&&fade<=0) return; fade=lim(fade+(in?d:-d)*.125f,0,1);          /* fades in and out over 8 steps of 1/30 s, like the game's own displays */
    AT(u8,box,PANE_ALPHA)=(u8)(fade*255); show(box,fade>0); if(fade<=0){ last=lit=-1; shown=0; return; }
    f32 k=D[3]*3.6f; if(k<0) k=-k; shown+=(k-shown)*lim(d*.45f,0,1); if(shown<.4f&&k<.4f) shown=0; int q=(int)(shown+.5f),n=(int)(shown/3.f+.5f); if(n>24) n=24; if(q>0&&!n) n=1;
    if(n!=lit){ int hot=n>18,was=lit>18; if(lit<0||hot!=was){ const char*const L[2]={"T_CarLitNo_00","T_CarLitUn_00"},*const O[2]={"T_CarHotNo_00","T_CarHotUn_00"}; for(int i=0;i<2;i++){ show(pane(s,L[i]),!hot); show(pane(s,O[i]),hot); } } lit=n; for(int i=0;i<24;i++) show(bars[i],i<n); }
    if(q!=last){ last=q; char b[8]; number(b,q); set_text(LAYOUT(s),"T_CarShadeNo_00",b); set_text(LAYOUT(s),"T_CarLitNo_00",b); set_text(LAYOUT(s),"T_CarHotNo_00",b); }
}
static void in_shrine_step(void);
u32 c_ui(u64 a){                                               /* no horse hints (Soothe, Whoa, Yah) while driving */
    u32 r=FN(u32,0xe71004,u64)(a); static int hid; static u32 at; in_shrine_step(); int in=inside>0; if(in) inside--; if(!inside) AT(u32,BOX,28*8)=0; gauge(in); in=in||(hid&&door_k==2); if(!in&&!hid) return r;
    u64 m=AT(u64,MAIN,0x1e374b8); if(!m) return r; u32 n=AT(u32,m,0x28); u64 s=at<n?screen(at):0; if(!s||!LAYOUT(s)||!part(s,"Pa_Guide_04")){ s=0; for(u32 i=0;i<n&&!s;i++){ u64 q=screen(i); if(q&&LAYOUT(q)&&part(q,"Pa_Guide_04")){ s=q; at=i; } } }
    if(s){ show(pane(s,"N_Align_00"),!in); hid=in; D[28]=at; D[29]=in; } return r;
}
/* ---- the rune ---- */
void c_setup(u64 heap,u32 field){                               /* a place is set up. Only Hyrule itself gets the part of the game that looks after the vehicle; shrines need it too */
    FN(void,0x11beb6c,void)(); if(field) return; u64 m=FN(u64,0xb361b8,u64)(heap); if(!m) return; FN(void,0xb36544,u64,u64)(m,heap); FN(void,0xb36630,u64)(m);
}
static int in_shrine(void){ f32*L=link_place(); return L&&L[7]<70&&L[3]>300&&L[3]<520&&L[11]>-140&&L[11]<140; }      /* the car's own shrine: nowhere else is the land so low there */
static int at_start(void){ f32*L=link_place(); return in_shrine()&&L[3]>402&&L[3]<418&&L[11]>58; }                         /* the driving test: the car comes only where the course begins */
u32 c_try(u64 m,u64 at){ AT(f32,m,0x38)=1000; if(in_shrine()) return at_start()&&AT(u8,m,0x17e)!=1; return FN(u32,0xb38c1c,u64,u64)(m,at); }     /* may the rune be used here? The game says no in every shrine */
u32 c_open(u64 a){ return in_shrine()?1:FN(u32,0xb09cec,u64)(a); }
u32 c_place(u64 m,const f32*at,u64 on){ return in_shrine()?1:FN(u32,0xb370b0,u64,const f32*,u64)(m,at,on); }
void c_ring(u64 m){                                            /* the ring on the ground: blue = there is room, red = there is none */
    if(!in_shrine()){ FN(void,0xb36cc0,u64)(m); return; } u32 no=FN(u32,0xb3872c,u64,u64,u64)(m,m+0x12c,m+0x138)||!at_start(); FN(void,0xb38a90,u64,u32)(m,no?1:0);
}
u32 c_summon(u64 mgr,const char*name,u64 heap,u64 out,u64 params,u64 x,u32 kind){   /* the game has found a free place and creates the vehicle: ours */
    { u64 m=AT(u64,MAIN,0x1e0cec8); if(m) AT(f32,m,0x38)=1000; }          /* the tank is always full */
    BOX[30]++; return FN(u32,0x1535b10,u64,const char*,u64,u64,u64,u64,u32)(mgr,NAME,heap,out,params,x,kind);
}
/* the driving test: on foot Link may only be in the first room, beside his car, and at the goal once the car stands in the bay. Anywhere else (walked off, fell, climbed) he is put back to the lift */
static void rules(void){
    static f32 t[3]={0,0,1}; static int homing,finished,fell; tick(t); u64 p=player(); if(!p||!in_shrine()){ homing=finished=fell=0; return; }
    if(D[50]>0) return;                                         /* for tests: rules off, written from outside */
    f32*L=(f32*)(p+0x398); f32 x=L[3]-400,y=L[7],z=L[11];
    /* he fell into the pit: the game makes the screen black and puts him back where he last stood. In that very moment, still in the black, he goes to the lift instead */
    if(y<-9) fell=1; else if(fell&&y>-6){ fell=0; homing=2; t[0]=0; }
    u64 ev=AT(u64,MAIN,0x1e3a638); if(homing<2&&(!ev||FN(u32,0x110df98,u64)(ev)&1)){ homing=0; return; }          /* another scene is running: the lift, the monk */
    if(homing){ u64 k=FN(u64,0x1530fd8,u64)(p),b=k?AT(u64,k,8):0; if(b){ f32 M[12]={-1,0,0,408,0,1,0,.1f,0,0,-1,75}; V v={0,0,0}; FN(void,0x12d3d24,u64,const f32*,u32)(b,M,1); FN(void,0x12d3210,u64,V*,f32)(b,&v,1.1920929e-07f); AT(f32,p,0x860)=.1f; } if(t[0]>(homing==2?15:8)) homing=0; return; }
    int near=0; for(int i=0;i<4;i++) if(seen[i].used){ f32*C=seen[i].m; f32 cx=C[3]-400,cz=C[11],dx=cx-x,dy=C[7]-y,dz=cz-z; if(dx*dx+dy*dy+dz*dz<25) near=1; if(cx>-14&&cx<-6&&cz>46&&cz<54&&C[7]>3&&C[7]<6) finished=1; }
    if(inside||door_k) return;
    int court=x>1.5f&&x<18.5f&&z>54&&y>-1,goal=finished&&x<-1.5f&&z>42&&y>3; if(court||goal||(near&&y>-6)) return;
    if(!playing()||y<-3) return;                                /* already falling: the game's black screen comes, see above */
    homing=1; t[0]=0; D[31]++;
}
static void test_car(void){                                    /* for tests: D[51]=1 creates a car at D[52] D[53] D[54], turned to D[55] (radians) */
    if(!(D[51]>0)) return; D[51]=0; struct { u64 vt,none; u8 list[0xc8]; } p; p.vt=AT(u64,MAIN,0x1d664b0)+0x10; p.none=0; FN(void,0x112615c,void*)(p.list); Str a=str("@P"),b=str("@R"); f32 r[3]={0,D[55],0};
    FN(void,0x1126168,void*,const void*,Str*,s32,s32)(p.list,&D[52],&a,12,4); FN(void,0x1126168,void*,const void*,Str*,s32,s32)(p.list,r,&b,12,4);
    FN(u32,0x1535b10,u64,const char*,u64,u64,void*,u64,u32)(AT(u64,AT(u64,MAIN,0x1d66550),0),NAME,AT(u64,AT(u64,AT(u64,MAIN,0x1d66558),0),0x28),0,&p,0,1);
}
static void in_shrine_step(void){                              /* shrines leave out the part of a frame that looks after the vehicle (ring, creating, fuel); it belongs to this same thread */
    rules(); test_car(); u64 m=AT(u64,MAIN,0x1e0cec8); if(!m||!playing()||!in_shrine()) return; FN(void,0xb366e0,u64)(m);
}
__attribute__((constructor,used)) static void car_start(void){ BOX[31]=(u64)D; }
