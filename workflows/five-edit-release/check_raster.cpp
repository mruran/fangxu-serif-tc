// Compare unhinted glyphs at a common origin. Allow a one-pixel edge halo.
#include <ft2build.h>
#include FT_FREETYPE_H
#include FT_MULTIPLE_MASTERS_H
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cmath>
struct Tile {
    FT_GlyphSlot slot;
    int at(int x,int y) const {
        x-=slot->bitmap_left; y+=slot->bitmap_top;
        const auto &b=slot->bitmap;
        if(x<0 || y<0 || x>=int(b.width) || y>=int(b.rows)) return 0;
        return b.buffer[y*b.pitch+x];
    }
};
int escaped(Tile a,Tile b) {
    int outside=0;
    const auto &s=*a.slot;
    for(int j=0;j<int(s.bitmap.rows);++j)for(int i=0;i<int(s.bitmap.width);++i){
        if(s.bitmap.buffer[j*s.bitmap.pitch+i]<64)continue;
        int x=s.bitmap_left+i,y=j-s.bitmap_top;
        if(b.at(x,y)>=24)continue;
        bool near=false;
        for(int v=-1;v<=1&&!near;++v)for(int u=-1;u<=1;++u)if(b.at(x+u,y+v)>=24){near=true;break;}
        outside+=!near;
    }
    return outside;
}
int main(int argc,char **argv){
    if(argc!=4)return 2;
    FT_Library lib;FT_Face a,b;
    if(FT_Init_FreeType(&lib)||FT_New_Face(lib,argv[1],0,&a)||FT_New_Face(lib,argv[2],0,&b)||a->num_glyphs!=b->num_glyphs)return 3;
    FT_Fixed weight=std::atoi(argv[3])*65536L;
    for(auto f:{a,b})if(FT_HAS_MULTIPLE_MASTERS(f)&&FT_Set_Var_Design_Coordinates(f,1,&weight))return 4;
    int issues=0;
    for(int px:{12,16,48}){
        int worst=0,blank=0,advance=0;
        for(auto f:{a,b})if(FT_Set_Pixel_Sizes(f,0,px))return 5;
        for(unsigned g=0;g<unsigned(a->num_glyphs);++g){
            for(auto f:{a,b})if(FT_Load_Glyph(f,g,FT_LOAD_NO_HINTING|FT_LOAD_NO_BITMAP)||FT_Render_Glyph(f->glyph,FT_RENDER_MODE_NORMAL))return 6;
            int lost=escaped({a->glyph},{b->glyph}),extra=escaped({b->glyph},{a->glyph});
            worst=std::max({worst,lost,extra});
            if(lost>5||extra>5){if(issues<12)std::printf("shape gid=%u px=%d lost=%d extra=%d\n",g,px,lost,extra);++issues;}
            if(bool(a->glyph->bitmap.width*a->glyph->bitmap.rows)!=bool(b->glyph->bitmap.width*b->glyph->bitmap.rows))++blank;
            if(std::abs(a->glyph->advance.x-b->glyph->advance.x)>4)++advance;
        }
        std::printf("%s px=%d glyphs=%ld maxEscaped=%d bitmapBoxEmptyDifferences=%d advanceDifferencesOver1of16px=%d\n",argv[3],px,a->num_glyphs,worst,blank,advance);
        if(advance)++issues;
    }
    return issues?1:0;
}
