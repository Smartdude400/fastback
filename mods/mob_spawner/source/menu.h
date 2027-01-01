/* ---- the pages. A new line in the menu: add it to the page's list below, and what it does to value() and act() ---- */
#include "unlock.h"
enum { ROOT,CHEATS,LINK,WORLD,UNLOCK,TAKE,PLACES,QUESTS,MOBS,VIEWS };
enum { OPEN,SWITCH,CHOOSE,NUMBER,DO,GET };                         /* kinds of line: opens a page | on and off | left and right choose, E does it | left and right change it at once | E does it | something to unlock, id = its number in unlock.h */
enum { R_NODMG=1,R_STAM,R_WEAR,R_ARROW,R_ONEHIT,R_FILL,R_FILLST,R_HEARTS,R_STAMINA,R_RUPEE,R_SPEED,R_TIME,R_CLOCK,R_WEATHER,R_MOON,R_BACK,R_SAVE,R_GOTO,R_FLY,R_CLIP,R_FLYSPEED };
typedef struct { const char*name; u8 kind,id; } Line; typedef struct { const char*name; int n; const Line*l; } Page;
static const Line L_ROOT[]={{"Cheats",OPEN,CHEATS},{"Link",OPEN,LINK},{"Items",OPEN,TAKE},{"Teleport",OPEN,PLACES},{"Unlock",OPEN,UNLOCK},{"Time and weather",OPEN,WORLD},{"Monsters and vehicles",OPEN,MOBS}};
static const Line L_CHEATS[]={{"No damage",SWITCH,R_NODMG},{"Endless stamina",SWITCH,R_STAM},{"Weapons never wear out",SWITCH,R_WEAR},{"Endless arrows",SWITCH,R_ARROW},{"One hit defeats enemies",SWITCH,R_ONEHIT},{"Fly",SWITCH,R_FLY},{"Noclip (through walls)",SWITCH,R_CLIP},{"Flying speed",NUMBER,R_FLYSPEED}};
static const Line L_LINK[]={{"Fill the hearts",DO,R_FILL},{"Fill the stamina",DO,R_FILLST},{"Hearts",NUMBER,R_HEARTS},{"Stamina wheels",NUMBER,R_STAMINA},{"Running speed",NUMBER,R_SPEED},{"Add rupees",CHOOSE,R_RUPEE}};
static const Line L_WORLD[]={{"Time of day",CHOOSE,R_TIME},{"Stop the clock",SWITCH,R_CLOCK},{"Weather",NUMBER,R_WEATHER},{"Blood moon",DO,R_MOON}};
static const Line L_UNLOCK[]={{"Everything but the story",GET,G_ALL},{"Shrines: show and travel",GET,G_SHRINE},{"Shrines: finish them",GET,G_SHRINE2},{"Towers and the map",GET,G_TOWER},{"Places on the map",GET,G_PLACE},{"Runes",GET,G_RUNE},{"Champions' abilities",GET,G_SOUL},{"Paraglider",GET,G_GLIDER},{"Great Fairies",GET,G_FAIRY},{"Room for weapons",GET,G_ROOM},{"Korok seeds",GET,G_KOROK},{"Hyrule Compendium",GET,G_BOOK},{"Memories",GET,G_MEMORY},{"Side quests: all",GET,G_SIDE},{"Shrine quests: all",GET,G_SHRINEQ},{"Quests one by one",OPEN,QUESTS},{"Divine Beasts (story)",GET,G_BEAST},{"Main quests: all (story)",GET,G_MAIN}};
static const Page PAGE[]={{"Mod menu",7,L_ROOT},{"Cheats",8,L_CHEATS},{"Link",6,L_LINK},{"Time and weather",4,L_WORLD},{"Unlock",18,L_UNLOCK}};
static const Line L_MINE[]={{"Back to where I was",DO,R_BACK},{"Remember this place: 1",DO,R_SAVE},{"Remember this place: 2",DO,R_SAVE+32},{"Remember this place: 3",DO,R_SAVE+64},{"Go to place 1",DO,R_GOTO},{"Go to place 2",DO,R_GOTO+32},{"Go to place 3",DO,R_GOTO+64}};
static f32 mine[3][4]; static int have_mine[3];
static const int RUP[5]={100,1000,10000,100000,-1000}; static const char*const RUPN[5]={"+ 100","+ 1000","+ 10000","+ 100000","- 1000"};
static const char*const TIMES[6]={"Morning","Noon","Evening","Night","Midnight","Dawn"}; static const f32 HOUR[6]={7,12,18,21.5f,0.1f,5};
static const char*const SKY[10]={"Natural","Clear","Cloudy","Rain","Heavy rain","Snow","Heavy snow","Thunderstorm","Thunder and rain","Sun shower"};
static const f32 SPEEDS[5]={1,1.25f,1.5f,2,3}; static const char*const SPEEDN[5]={"Normal","x 1.25","x 1.5","x 2","x 3"};
typedef struct { const char*name; Bonus b; } Extra;
static const Extra BLADE[]={{"none",{0,0}},{"attack + 20",{1,20}},{"attack + 50",{1,50}},{"attack + 100",{1,100}},{"critical hits",{4,0}},{"long throw",{8,0}}}, BOWS[]={{"none",{0,0}},{"attack + 50",{1,50}},{"five arrows",{16,5}},{"quick shot",{64,0}}}, SHIELDS[]={{"none",{0,0}},{"guard + 50",{256,50}},{"better surfing",{128,0}}};
static const int MUCH[6]={1,5,10,50,100,999};
static int view,row[VIEWS][24],top[VIEWS][24],grp[VIEWS],many,much=1,blade,bow,shield,best,pick_r,pick_t,speed_i;
#define ROWS 8
static int groups(int v){ return v==TAKE?ITEMPAGES:v==PLACES?PLACEPAGES+1:v==QUESTS?QUESTPAGES:v==MOBS?GROUPS:1; }
static int lines(void){ int g=grp[view]; return view<TAKE?PAGE[view].n:view==TAKE?ITEMPAGE[g].n:view==PLACES?(g?PLACEPAGE[g-1].n:7):view==QUESTS?QUESTPAGE[g].n:GROUP[g].n; }
static const char* title(void){ int g=grp[view]; return view<TAKE?PAGE[view].name:view==TAKE?ITEMPAGE[g].name:view==PLACES?(g?PLACEPAGE[g-1].name:"My places"):view==QUESTS?QUESTPAGE[g].name:GROUP[g].name; }
static const Line* line(int i){ return view<TAKE?&PAGE[view].l[i]:view==PLACES&&!grp[view]?&L_MINE[i]:0; }
static const char* name(int i){ int g=grp[view]; const Line*l=line(i); return l?l->name:view==TAKE?ITEMPAGE[g].item[i].name:view==PLACES?PLACEPAGE[g-1].place[i].name:view==QUESTS?QUESTPAGE[g].q[i].name:GROUP[g].mob[i].name; }
static int* flag(int id){ return id==R_NODMG?&no_damage:id==R_STAM?&stamina_free:id==R_WEAR?&no_wear:id==R_ARROW?&arrows_free:id==R_ONEHIT?&one_hit:id==R_CLOCK?&clock_stop:id==R_FLY?&fly:id==R_CLIP?&noclip:0; }
static const char* value(const Line*l,char*b){                 /* what stands at the right end of a line */
    if(!l) return " "; if(l->kind==SWITCH) return *flag(l->id)?"ON":"off"; if(l->kind==OPEN) return " "; if(l->kind==GET) return progress(l->id,b);
    switch(l->id&31){
        case R_HEARTS: if(l->kind==NUMBER){ number(b,hearts()); return b; } break;
        case R_STAMINA: if(l->kind==NUMBER){ int s=stamina(),k=number(b,s/1000); b[k++]='.'; number(b+k,s%1000/100); return b; } break;
        case R_FLYSPEED: return FLYN[fly_i]; case R_SPEED: return SPEEDN[speed_i]; case R_RUPEE: return RUPN[pick_r]; case R_TIME: return TIMES[pick_t]; case R_WEATHER: return SKY[weather_k];
        case R_BACK: return have_from?" ":"-"; case R_SAVE: return have_mine[l->id>>5]?"set":" "; case R_GOTO: return have_mine[l->id>>5]?" ":"-";
    }
    return " ";
}
static int step(int v,int d,int n){ return (v+d+n)%n; }
static void change(const Line*l,int d){                        /* left and right */
    switch(l->id&31){
        case R_HEARTS: set_hearts(hearts()+d); break; case R_STAMINA: set_stamina(stamina()+200*d); break;
        case R_FLYSPEED: fly_i=step(fly_i,d,6); break; case R_SPEED: speed_i=step(speed_i,d,5); speed_k=SPEEDS[speed_i]; break; case R_RUPEE: pick_r=step(pick_r,d,5); break;
        case R_TIME: pick_t=step(pick_t,d,6); break; case R_WEATHER: weather_k=step(weather_k,d,10); break;
    }
}
static void act(const Line*l){                                 /* E */
    int k=l->id>>5; static char b[32]; f32 o[4];
    if(l->kind==GET){ ask(l->id,0); return; }
    if(l->kind==SWITCH){ int*f=flag(l->id); *f=!*f; if(*f&&(l->id==R_FLY||l->id==R_CLIP)) say("Space: up     Shift: down"); return; } if(l->kind==NUMBER){ change(l,1); return; }
    switch(l->id&31){
        case R_FILL: fill_hearts(); say("Hearts filled"); break; case R_FILLST: fill_stamina(); say("Stamina filled"); break;
        case R_RUPEE: { int h2=rupees()+RUP[pick_r],n=0; h2=h2<0?0:h2>999999?999999:h2; add_rupees(RUP[pick_r]); const char*h="You have "; while(*h) b[n++]=*h++; n+=number(b+n,h2); h=" rupees"; while(*h) b[n++]=*h++; b[n]=0; say(b); break; }
        case R_TIME: set_time(HOUR[pick_t]); say("Time changed"); break; case R_MOON: if(in_field()){ blood_moon(); open=0; } else say("Leave the shrine first"); break;
        case R_BACK: if(!have_from) say("You have not teleported yet"); else { for(int i=0;i<4;i++) o[i]=from[i]; if(go(o)) open=0; } break;
        case R_SAVE: if(!in_field()) say("Leave the shrine first"); else { here(mine[k]); have_mine[k]=1; say("Remembered until you close the game"); } break;
        case R_GOTO: if(!have_mine[k]) say("Nothing remembered here yet"); else if(go(mine[k])) open=0; break;
    }
}
static const char* extra(char*b){                              /* bottom left: what Space changes */
    const char*h; int x=view==TAKE?ITEMPAGE[grp[view]].extra:0,n=-1; const char*v=0;
    if(view==MOBS){ h="Amount  "; n=MANY[many]; } else if(x==1){ h="Amount  "; n=MUCH[much]; } else if(x==5){ h="Upgrades:  "; v=best?"all":"none"; } else if(x){ h="Bonus:  "; v=(x==2?BLADE[blade]:x==3?BOWS[bow]:SHIELDS[shield]).name; } else return " ";
    int k=0; while(*h) b[k++]=*h++; if(v){ while(*v) b[k++]=*v++; b[k]=0; } else number(b+k,n); return b;
}
static void space(void){ int x=view==TAKE?ITEMPAGE[grp[view]].extra:0; if(view==MOBS) many=(many+1)%5; else if(x==1) much=(much+1)%6; else if(x==2) blade=(blade+1)%6; else if(x==3) bow=(bow+1)%4; else if(x==4) shield=(shield+1)%3; else if(x==5) best=!best; }
static void take_row(const Thing*i,int x){
    const Extra*e=x==2?&BLADE[blade]:x==3?&BOWS[bow]:x==4?&SHIELDS[shield]:0; const char*n=x==5&&best&&i->best?i->best:i->actor; int ok;
    ok=take(n,x==1?MUCH[much]:i->value,e&&e->b.kind?&e->b:0);
    say(ok?"Taken":"No room for it");
}
static const char* help(void){
    if(view==TAKE) return ITEMPAGE[grp[view]].extra?"E: take     Space: change     Shift: back":"E: take     Shift: back"; if(view==QUESTS) return "E: finish it     A / D: page     Shift: back"; if(view==MOBS) return "E: spawn     Space: amount     Shift: back"; const Line*l=line(row[view][grp[view]]); if(!l) return "E: go there     Shift: back"; if(view==ROOT) return "E: open     Shift: close";
    if(l->kind==OPEN) return "E: open     Shift: back"; if(l->kind==GET) return "E: unlock     Shift: back";
    return l->kind==SWITCH?"E: on / off     Shift: back":l->kind==NUMBER?"A / D: change     Shift: back":l->kind==CHOOSE?"A / D: choose     E: do it     Shift: back":"E: do it     Shift: back";
}
static const char*const ROW[ROWS]={"T_MobRow_00","T_MobRow_01","T_MobRow_02","T_MobRow_03","T_MobRow_04","T_MobRow_05","T_MobRow_06","T_MobRow_07"},*const VAL[ROWS]={"T_MobVal_00","T_MobVal_01","T_MobVal_02","T_MobVal_03","T_MobVal_04","T_MobVal_05","T_MobVal_06","T_MobVal_07"};
static void draw(u64 s){
    u64 l=LAYOUT(s); int g=grp[view],n=lines(),r=row[view][g],t=top[view][g]; if(r<t) t=r; if(r>t+ROWS-1) t=r-ROWS+1; top[view][g]=t; char b[40];
    set_text(l,"T_MobTitle_00",title());
    for(int i=0;i<ROWS;i++){ int in=t+i<n; set_text(l,ROW[i],in?name(t+i):" "); set_text(l,VAL[i],!in?" ":view==QUESTS?quest_state(&QUESTPAGE[g].q[t+i]):value(line(t+i),b)); }
    u64 m=pane(s,"P_MobRow_00"); if(m){ PANE_Y(m)=106.f-30.f*(r-t); AT(u8,m,0x58)|=0x10;          /* 0x10: place has changed */ }
    int more=groups(view)>1; show(pane(s,"P_MobLeft_00"),more); show(pane(s,"P_MobRight_00"),more); set_text(l,"T_MobMany_00",extra(b));
    int k=number(b,r+1); b[k++]=' '; b[k++]='/'; b[k++]=' '; number(b+k,n); set_text(l,"T_MobPage_00",b); set_text(l,"T_MobHelp_00",note?note:help());
}
void c_frame(u64 a){
    FN(void,0xe67a14,u64)(a); uiframe++; BOX[24]=uiframe; static u64 last; static f32 t[3]={0,0,1}; static u32 before; static int fast; tick(t); tick(note_t);
    alive=!AT(u32,MAIN,0x1e1611c)&&AT(u64,MAIN,0x1e13ed0)&&player()&&*life_of(player())>0; BOX[31]=alive; if(alive&&BOX[30]>=1000000){ u32 q=BOX[30]-1000000; BOX[30]=0; if(q>=90&&q<94){ *(q<92?&fly:&noclip)=q&1; q=99; } sure=q<100?(int)q:G_QUEST; sure_q=q<100?0:&QUESTPAGE[(q-100)/1000].q[(q-100)%1000]; note_t[0]=0; ask(sure,sure_q); }          /* for tests: 1000000+number, quests 1000100+page*1000+row */
    if(alive&&BOX[30]&&!want){ u32 q=BOX[30]-1; BOX[30]=0; if(q%100000/100<GROUPS&&(int)(q%100)<GROUP[q%100000/100].n){ wantn=q/100000+1; want=&GROUP[q%100000/100].mob[q%100]; } } work();     /* BOX[30]: for tests, group*100+row+1 */          /* 1e1611c: 0 while playing, 2 in the inventory and on the map */
    if(alive){ cheats(); unlock_step(); }
    u64 s=screen(37); if(!s||!LAYOUT(s)) return; u64 box=pane(s,"N_MobMenu_00"); if(!box) return;
    u32 e=down; down=0; int fresh=s!=last; last=s;
    if(open&&!alive) open=0;                              /* pause, talking, loading: closes by itself */
    if(toggle){ toggle=0; open=!open; mute=1; fresh=1; e=0; }
    { static f32 st[3]={0,0,1}; tick(st); if(stand==1){ stand=2; st[0]=0; } pulse=stand==2&&st[0]>12&&st[0]<=15; if(stand==2&&st[0]>15) stand=0; }
    show(box,open); BOX[26]=open|view<<8|row[view][grp[view]]<<16|(u64)grp[view]<<32; if(!open) return;
    if(note&&note_t[0]>75){ note=0; fresh=1; } if(unlock_news){ unlock_news=0; fresh=1; }
    u32 d=held&(UP|DOWN|LEFT|RIGHT); if(d!=before){ before=d; t[0]=-11; fast=0; } else if(d&&t[0]>3){ t[0]=0; e|=d; if(fast<99) fast++; }
    int g=grp[view],n=lines(); int*r=&row[view][g]; const Line*l=line(*r); int by=fast>12&&n>20?4:1; const char*was=note;
    if(e&UP) *r=*r?(*r<by?0:*r-by):(by>1?0:n-1); else if(e&DOWN) *r=*r<n-1?(*r+by>n-1?n-1:*r+by):(by>1?n-1:0);          /* held for long: four at a time, and stops at the end */
    else if(e&(LEFT|RIGHT)){ int k=e&LEFT?-1:1; if(l&&(l->kind==CHOOSE||l->kind==NUMBER)) change(l,k); else if(groups(view)>1) grp[view]=step(g,k,groups(view)); }
    else if(e&X) space();
    else if(e&B){ mute=1; note=0; if(view==ROOT){ open=0; show(box,0); return; } view=view==QUESTS?UNLOCK:ROOT; }
    else if(e&A){
        if(l&&l->kind==OPEN) view=l->id; else if(l) act(l);
        else if(view==TAKE) take_row(&ITEMPAGE[g].item[*r],ITEMPAGE[g].extra);
        else if(view==PLACES){ const Place*p=&PLACEPAGE[g-1].place[*r]; f32 o[4]={p->x,p->y,p->z,p->a}; if(go(o)) open=0; }
        else if(view==QUESTS) ask(G_QUEST,&QUESTPAGE[g].q[*r]);
        else if(!want){ wantn=MANY[many]; want=&GROUP[g].mob[*r]; }
        if(!open){ mute=1; show(box,0); return; }
    }
    if(fresh||e||note!=was) draw(s);
}
