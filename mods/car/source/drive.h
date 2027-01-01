/* How the car drives. The car keeps a speed and a wheel position of its own; the keys change only those two numbers.
   The vehicle of the game is three bodies (frame, front wheel, rear wheel). Every step:
     drive_begin   before the game does anything: what did the last step of physics do with the car (walls, ground, falling)?
     drive_end     after the game has done everything: all three bodies get exactly the movement the car wants. Nothing of the game's motorbike is left.
   The bodies have no grip on the ground; grip is worked out here. Axes: left, up, fwd. Numbers: drive.txt */
#define GET_PLACE 0x12d3fa8
#define GET_V     0x12d4c5c
#define GET_W     0x12d4cc8
#define SET_V     0x12d3210
#define SET_GRIP  0x12d6b48
#define HEIGHT    .41f                                         /* the wheels' middles are normally so far above the frame's zero point */
#define REAR      1.357f                                       /* the rear axle is so far behind the middle */
typedef struct { u64 v; f32 speed,wheel,air,rest; V was,fly; int flying; f32 tip; } Car;
static Car cars[4];
#define LOGN 700
static f32 LOG[LOGN][16];                                      /* for tests: every step written down while D[57] counts up to LOGN (drive_log.py) */
static V mul(V a,f32 k){ return (V){a.x*k,a.y*k,a.z*k}; }
static V add(V a,V b){ return (V){a.x+b.x,a.y+b.y,a.z+b.z}; }
static V cross(V a,V b){ return (V){a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x}; }
static V get(u64 f,u64 b){ V r; FN(void,f,u64,V*)(b,&r); return r; }
static f32 size(f32 x){ return x<0?-x:x; }
static f32 toward(f32 x,f32 to,f32 by){ if(by<0) by=0; return x<to?(x+by<to?x+by:to):(x-by>to?x-by:to); }
/* turns the frame and both wheels together around the long axis, until the car is upright: it must not lean at all, and asking the physics for it is not enough */
static void upright(u64 b,const u64*k,const f32*M,V left,V up,V fwd,f32 h){
    f32 a=lim(left.y,-5*h,5*h); if(size(a)<.0005f) return; f32 s,c; sincos_(a,&s,&c); V l=add(mul(left,c),mul(up,-s)),u=add(mul(up,c),mul(left,s));          /* a small turn: left sinks or rises by a */
    for(int i=0;i<3;i++){ u64 x=i<2?k[i]:b; f32 P[12],N[12]; FN(void,GET_PLACE,u64,f32*)(x,P); V r={P[3]-M[3],P[7]-M[7],P[11]-M[11]};
        for(int j=0;j<4;j++){ V q=j<3?(V){P[j],P[4+j],P[8+j]}:r,n=add(add(mul(l,dot(q,left)),mul(u,dot(q,up))),mul(fwd,dot(q,fwd))); N[j]=n.x; N[4+j]=n.y; N[8+j]=n.z; } N[3]+=M[3]; N[7]+=M[7]; N[11]+=M[11]; FN(void,0x12d3d24,u64,const f32*,u32)(x,N,1); }
}
static Car* car_of(u64 v,int make){
    static u32 next; for(int i=0;i<4;i++) if(cars[i].v==v) return &cars[i]; if(!make) return 0;
    Car*c=&cars[next++&3]; for(u32 i=0;i<sizeof(Car)/4;i++) ((u32*)c)[i]=0; c->v=v; return c;
}
void drive_begin(u64 v){
    FN(void,0xb93184,u64)(v); if(!is_car(v)) return; u64 b=AT(u64,v,0xbb8); if(!b) return;
    Car*c=car_of(v,1); c->was=get(GET_V,b);
}
void drive_end(u64 v){
    FN(void,0x5cb838,u64)(v); Car*c=is_car(v)?car_of(v,0):0; if(!c) return; D[1]++; int mine=remember(v); u64 b=AT(u64,v,0xbb8); if(!b) return;
    f32 h=step_time(),M[12]; if(h<=0) return; if(h>.05f) h=.05f; FN(void,GET_PLACE,u64,f32*)(b,M); V left={M[0],M[4],M[8]},up={M[1],M[5],M[9]},fwd={M[2],M[6],M[10]};
    /* the keys */
    f32 side_key=0,gas=0; if(mine){ side_key=lim(AT(s32,BOX,28*8+8)/21000.f,-1,1); gas=lim(AT(s32,BOX,28*8+12)/21000.f,-1,1); if(size(side_key)<.15f) side_key=0; if(size(gas)<.3f) gas=0; }
    /* the two wheels: does one touch the ground? */
    V had[2],at[2]; u64 k[2]; f32 deep[2]; int touch=0,still=AT(u8,v,0xf8b)>>4&1;
    for(int i=0;i<2;i++){ u64 x=AT(u64,v,0xdd0+8*i); k[i]=x?AT(u64,x,0):0; if(!k[i]) return; f32 P[12]; FN(void,GET_PLACE,u64,f32*)(k[i],P); at[i]=(V){P[3]-M[3],P[7]-M[7],P[11]-M[11]}; had[i]=get(GET_V,k[i]); deep[i]=dot(at[i],up)-HEIGHT; D[44+i]=AT(u8,x,0x13d)!=0; touch+=D[44+i]>0; }
    if(touch) c->air=0; else c->air+=h; int ground=c->air<.05f; D[43]=ground; D[46]=c->air; D[47]=deep[0]; D[48]=deep[1];
    f32 along=dot(c->was,fwd),across=dot(c->was,left),rise=dot(get(GET_V,b),up); V spin=get(GET_W,b);          /* up and down and tipping: as the game's springs and its falling want it */
    /* ran into something: less than half of the speed is left. Or something else moves the car */
    { int way=c->speed<0?-1:1; f32 real=along*way,want=size(c->speed); if(!ground||real>want+2.5f) c->speed=along; else if(want>.8f&&real<want*.5f){ f32 push=(way>0?gas>0:gas<0)?3.f:0; c->speed=way*(real>push?real:want<push?want:push); } }          /* with the key held it keeps pushing with 3 metres per second: enough for a small step or stone, which would otherwise hold it for ever */
    /* the speed: W speeds up, S brakes and then goes backwards, nothing = it rolls out. Nobody in it: brakes on */
    if(ground){ f32 s=c->speed,top=R(top_speed);
        if(!mine) s=toward(s,0,h*60); else if(gas>0) s=s<0?toward(s,0,h*R(brake)):s<top*gas?toward(s,top*gas,h*(R(speed_up)*(1.15f-s/top)-(fwd.y>.12f?lim(fwd.y*R(uphill),0,R(speed_up)*.7f):0))):toward(s,top*gas,h*R(roll_out)); else if(gas<0) s=s>.05f?toward(s,0,-gas*h*R(brake)):toward(s,gas*R(reverse),h*R(speed_up)); else s=toward(s,0,h*R(roll_out));
        c->speed=s; }
    /* the front wheels: turn while the key is held, go back as soon as it is let go */
    { f32 w=c->wheel,to=side_key; int back=to==0||w*to<0||size(w)>size(to); c->wheel=toward(w,w*to<0?0:to,h/(back?R(steer_back):R(steer_time))); }
    f32 s=c->speed,q=size(s),bend=q/R(turn_circle),most=R(turn_grip)/(q>1?q:1),turn; f32 held=bend>most?most/bend:1; turn=-c->wheel*bend*held*(s<0?-1:1);
    /* turning round itself: the turn and staying level. Tipping forwards and back is left to the springs; in the air the nose slowly follows the way it flies */
    f32 roll=up.y<0?3.f:ground?0:lim(-left.y*12,-5,5),nose=dot(spin,left); if(!ground){ turn=dot(spin,up); if(!c->flying) c->tip=lim(nose,-1,1); f32 path=lim(c->was.y*.02f,-.2f,.12f); c->tip+=(lim((fwd.y-path)*4,-1.5f,1.5f)-c->tip)*lim(h*8,0,1); nose=c->tip; }
    V w=add(add(mul(up,turn),mul(fwd,roll)),mul(left,nose));
    /* the movement: on the ground along its nose, the rear axle never slides sideways. Up and down is left to the springs and to falling; in the air it just flies on */
    V to; if(!ground){                                         /* in the air: it flies on as it left the ground and falls; the game would push it faster and faster. If the last step of physics changed much, it hit something: go on from there */
        V gone=add(c->was,mul(c->fly,-1)); f32 much=1.f+60*h; if(!c->flying||dot(gone,gone)>much*much) c->fly=c->was; c->flying=1; c->fly.y-=R(gravity)*h; to=c->fly; c->speed=dot((V){to.x,0,to.z},fwd); }
    else { c->flying=0; rise=lim(rise,-15,2.5f);          /* landing must not throw it up again */
         f32 slide=toward(across-turn*REAR,0,h*R(side_grip)); to=add(add(mul(fwd,s),mul(left,turn*REAR+slide)),mul(up,rise)); }
    if(!mine&&ground&&q<.05f) c->rest+=h; else c->rest=0;
    if(c->rest>.3f){ c->speed=0; FN(u32,SET_SPIN,u64,V*)(b,&w); FN(void,SET_GRIP,u64,f32)(b,1); for(int i=0;i<2;i++) FN(void,SET_GRIP,u64,f32)(k[i],1); goto seen; }          /* parked: it has grip again and the game lets it come to rest; only then can Link get in */
    if(ground&&up.y>.3f) upright(b,k,M,left,up,fwd,h);
    FN(u32,SET_V,u64,V*,f32)(b,&to,1.1920929e-07f); FN(u32,SET_SPIN,u64,V*)(b,&w); FN(void,SET_GRIP,u64,f32)(b,0);
    for(int i=0;i<2;i++){                                       /* the wheels go along with the frame; up and down they move on their own springs (in the air they go back to their normal height). They do not spin: spinning wheels are gyroscopes and would tip the car in every bend. The wheels one sees are turned in parts() */
        V z=add(to,cross(w,at[i])); z=ground?add(z,mul(up,lim(dot(had[i],up)-dot(z,up),-8,8))):add(z,mul(up,lim(-deep[i]*6,-1,1))); FN(u32,SET_V,u64,V*,f32)(k[i],&z,1.1920929e-07f); FN(u32,SET_SPIN,u64,V*)(k[i],&w); FN(void,SET_GRIP,u64,f32)(k[i],0); }
    seen:
    if(D[57]>0){ int n=(int)D[57]-1; if(n<LOGN){ f32*o=LOG[n],*C=M; o[0]=h; o[1]=C[3]; o[2]=C[7]; o[3]=C[11]; o[4]=c->speed; o[5]=along; o[6]=c->was.y; o[7]=deep[0]; o[8]=deep[1]; o[9]=ground+2*(D[44]>0)+4*(D[45]>0)+8*still+16*mine; o[10]=fwd.y; o[11]=left.y; o[12]=dot(spin,fwd); o[13]=roll; o[14]=c->wheel; o[15]=turn; D[57]++; } else D[57]=0; }
    /* what is seen: wheels, steering wheel, door, speed display */
    if(mine||!inside){ steer=-c->wheel*(.2f+.3f*held); D[2]=left.y; D[3]=s; AT(f32,BOX,28*8+4)=s; D[4]=turn; D[10]=up.y; D[12]=across; D[13]=steer; D[15]=c->wheel; D[9]=h; D[38]=along; D[39]=c->was.y; AT(u64,D,160)=v; }
    { u64 p=player(); if(p&&mine){ f32*L=(f32*)(p+0x398),*C=(f32*)(v+0x398); V r={L[3]-C[3],L[7]-C[7],L[11]-C[11]},cl={C[0],C[4],C[8]},cu={C[1],C[5],C[9]},cf={C[2],C[6],C[10]}; D[17]=dot(r,cl); D[18]=dot(r,cu); D[19]=dot(r,cf); } }
    if(mine||!inside){ doors(v); D[14]=door; parts(v,s,h); }
}
