/* Unlocking: the game remembers everything that happened as yes/no values and numbers, each with a name. lists.h has the names as numbers (from lists.py).
   Everything goes through the game's own routines, a few at a time, so that it can react to each; the changes go into the next save and cannot be taken back. */
enum { G_ALL,G_SHRINE,G_SHRINE2,G_TOWER,G_PLACE,G_RUNE,G_SOUL,G_GLIDER,G_FAIRY,G_ROOM,G_KOROK,G_BOOK,G_MEMORY,G_SIDE,G_SHRINEQ,G_BEAST,G_MAIN,G_COUNT,G_QUEST };
#define LEN(a) (int)(sizeof(a)/sizeof(*a))
static int unlock_news;                                        /* the lines must be drawn again */
/* the memories. +8 yes/no values, +0x18 numbers; a list is {count, pointer}. 113226c: where is this name? */
static u64 store(void){ u64 g=FLAGS,a=g?AT(u64,g,0xbe0):0; return a?AT(u64,a,0):0; }
static int get_yes(u32 name){ u64 m=store(); if(!m) return 0; s32 i=FN(s32,0x113226c,u64,u32)(m+8,name); u8 v=0; if(i>=0) FN(u32,0x1137150,u8*,u32,u64,s32,u32)(&v,AT(u32,m,8),AT(u64,m,0x10),i,0); return v; }
static int get_num(u32 name){ u64 m=store(); if(!m) return 0; s32 i=FN(s32,0x113226c,u64,u32)(m+0x18,name),v=0; if(i>=0) FN(u32,0x11371f0,s32*,u32,u64,s32,u32)(&v,AT(u32,m,0x18),AT(u64,m,0x20),i,0); return v; }
static void put(int number_,u32 name,s32 v){                   /* as the game's bc1640 and d3b480 do it: also into the second copy, if there is one. Last two: no question whether programs may write it, also if it is one that changes only once */
    u64 g=FLAGS; if(!g||AT(u8,g,0xbea)) return; for(int k=0;k<2;k++){ u64 a=AT(u64,g,0xbd8+8*k),m=a&&(!k||AT(u8,g,0xbe9))?AT(u64,a,0):0; if(!m) continue;
        s32 i=FN(s32,0x113226c,u64,u32)(m+(number_?0x18:8),name); if(i>=0) FN(u32,number_?0x1138e00:0x1138814,u64,s32,s32,u32,u32)(m,v,i,0,1); }
}
#define H_(s) hash_(s)                                       /* the number of a name */
static u32 hash_(const char*s){ u32 c=~0u; while(*s){ c^=(u8)*s++; for(int i=0;i<8;i++) c=c>>1^(0xedb88320u&-(c&1)); } return ~c; }
static const char*const SOUL[4]={"Obj_HeroSoul_Zora","Obj_HeroSoul_Rito","Obj_HeroSoul_Goron","Obj_HeroSoul_Gerudo"},*const SOULF[4]={"IsGet_Obj_HeroSoul_Zora","IsGet_Obj_HeroSoul_Rito","IsGet_Obj_HeroSoul_Goron","IsGet_Obj_HeroSoul_Gerudo"};
static const char*const ROOMF[3]={"WeaponPorchStockNum","BowPorchStockNum","ShieldPorchStockNum"}; static const int ROOMN[3]={20,14,20};
static int count(const u32*f,int n,int number_){ int k=0; for(int i=0;i<n;i++) k+=number_?get_num(f[i])!=0:get_yes(f[i]); return k; }
/* ---- what is waiting to be done ---- */
typedef struct { const u32*f; int n,number_; s32 v; int fresh; } Task; static Task todo[200]; static int todo_n,todo_i,todo_at;
static int orbs,seeds;
static void add_task(const u32*f,int n,int number_,s32 v,int fresh){ if(todo_n<LEN(todo)) todo[todo_n++]=(Task){f,n,number_,v,fresh}; }
#define ALL_OF(a,number_,v) add_task(a,LEN(a),number_,v,0)
static void finish_quest(const Quest*q){ add_task(q->f,q->n,0,1,0); }
static void finish_page(int p){ for(int i=0;i<QUESTPAGE[p].n;i++) finish_quest(&QUESTPAGE[p].q[i]); }
static void plan(int id,const Quest*q){
    if(id==G_ALL){ for(int i=1;i<=G_SHRINEQ;i++) plan(i,0); return; }
    switch(id){
        case G_SHRINE: ALL_OF(U_shrine_see,1,1); ALL_OF(U_shrine_open,0,1); break;
        case G_SHRINE2: plan(G_SHRINE,0); add_task(U_shrine_clear,LEN(U_shrine_clear),0,1,1); break;          /* 1: an orb for each that was not finished yet */
        case G_TOWER: ALL_OF(U_tower_see,1,1); ALL_OF(U_tower,0,1); break;
        case G_PLACE: ALL_OF(U_place,1,1); break; case G_RUNE: ALL_OF(U_rune,0,1); break; case G_FAIRY: ALL_OF(U_fairy,0,1); if(get_num(H_("FairyRevivalNum"))<4) put(1,H_("FairyRevivalNum"),4); break;
        case G_SOUL: for(int i=0;i<4;i++) if(!get_yes(H_(SOULF[i]))) take(SOUL[i],1,0); break;
        case G_GLIDER: if(!get_yes(H_("IsGet_PlayerStole2"))) take("PlayerStole2",1,0); break;
        case G_ROOM: for(int i=0;i<3;i++) if(get_num(H_(ROOMF[i]))<ROOMN[i]) put(1,H_(ROOMF[i]),ROOMN[i]); break;
        case G_KOROK: add_task(U_korok,LEN(U_korok),0,1,2); break;          /* 2: a seed for each */
        case G_BOOK: ALL_OF(U_book_size,1,-1); ALL_OF(U_book,0,1); break;          /* -1: the picture that is sold in Hateno */
        case G_MEMORY: ALL_OF(U_memory,0,1); ALL_OF(U_photo,0,1); break;
        case G_MAIN: finish_page(0); break; case G_SHRINEQ: finish_page(1); break; case G_SIDE: finish_page(2); break;
        case G_BEAST: ALL_OF(U_beast,0,1); plan(G_SOUL,0); break;
        case G_QUEST: if(q) finish_quest(q); break;
    }
}
static int sure=-1; static const Quest*sure_q;
static void ask(int id,const Quest*q){                         /* E: the first time only a question */
    if(todo_n){ say("Still unlocking, one moment"); return; } if(sure!=id||sure_q!=q||note_t[0]>75){ sure=id; sure_q=q; say("E again: this stays in your save"); return; }
    sure=-1; sure_q=0; orbs=seeds=0; todo_i=todo_at=0; plan(id,q); unlock_news=1; say(todo_n?"Unlocking ...":"Done");
}
static void unlock_step(void){                                 /* every frame: 12 memories. One that is already right is not touched */
    if(!todo_n) return;
    for(int k=0;k<12;k++){
        if(todo_i>=todo_n){ todo_n=0; unlock_news=1; if(orbs) take("Obj_DungeonClearSeal",orbs,0); if(seeds){ take("Obj_KorokNuts",seeds,0); put(1,H_("HiddenKorok_Number"),900); put(0,H_("HiddenKorok_First"),1); } if(orbs) put(1,H_("DungeonClearCounter"),count(U_shrine_clear,LEN(U_shrine_clear),0)); say("Done"); return; }
        Task*t=&todo[todo_i]; if(todo_at>=t->n){ todo_i++; todo_at=0; continue; }
        u32 f=t->f[todo_at++]; if(t->number_){ if(get_num(f)==0||(t->v<0&&get_num(f)!=t->v)) put(1,f,t->v); } else if(!get_yes(f)){ put(0,f,1); if(t->fresh==1) orbs++; if(t->fresh==2) seeds++; }
    }
    BOX[21]=(u64)todo_i<<32|(u32)todo_at; if(!(todo_at%120)) unlock_news=1;
}
/* ---- what stands at the right of a line: how much of it is there ---- */
static const char* part_of(char*b,int k,int n){ if(k>=n) return "all"; int i=number(b,k); b[i++]=' '; b[i++]='/'; b[i++]=' '; number(b+i,n); return b; }
static int quest_done(const Quest*q){ return get_yes(q->f[q->n-1]); }
static const char* quest_state(const Quest*q){ return quest_done(q)?"finished":q->n>1&&get_yes(q->f[1])?"begun":" "; }
static const char* quests_done(char*b,int p){ int k=0; for(int i=0;i<QUESTPAGE[p].n;i++) k+=quest_done(&QUESTPAGE[p].q[i]); return part_of(b,k,QUESTPAGE[p].n); }
#define PART(a,number_) part_of(b,count(a,LEN(a),number_),LEN(a))
static const char* progress(int id,char*b){
    switch(id){
        case G_SHRINE: return PART(U_shrine_see,1); case G_SHRINE2: return PART(U_shrine_clear,0); case G_TOWER: return PART(U_tower,0); case G_PLACE: return PART(U_place,1); case G_RUNE: return PART(U_rune,0);
        case G_FAIRY: return PART(U_fairy,0); case G_KOROK: return PART(U_korok,0); case G_BOOK: return PART(U_book,0); case G_MEMORY: return PART(U_memory,0); case G_BEAST: return PART(U_beast,0);
        case G_MAIN: return quests_done(b,0); case G_SHRINEQ: return quests_done(b,1); case G_SIDE: return quests_done(b,2); case G_GLIDER: return get_yes(H_("IsGet_PlayerStole2"))?"all":" ";
        case G_SOUL: { int k=0; for(int i=0;i<4;i++) k+=get_yes(H_(SOULF[i])); return part_of(b,k,4); } case G_ROOM: { int k=0; for(int i=0;i<3;i++) k+=get_num(H_(ROOMF[i])); return part_of(b,k,54); }
    }
    return " ";
}
