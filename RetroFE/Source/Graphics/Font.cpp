/* This file is part of RetroFE.
 *
 * RetroFE is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * RetroFE is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with RetroFE.  If not, see <http://www.gnu.org/licenses/>.
 */
#include "Font.h"
#include "../SDL.h"
#include "../Utility/Log.h"
#include <SDL3/SDL.h>
#include <SDL3_ttf/SDL_ttf.h>
#include <cstdio>
#include <cstring>

Font::Font(std::string fontPath, int fontSize, SDL_Color color, int monitor)
    : texture(NULL)
    , fontPath_(fontPath)
    , fontSize_(fontSize)
    , color_(color)
    , monitor_(monitor)
{
}

Font::~Font()
{
    deInitialize();
}

SDL_Texture *Font::getTexture()
{
    return texture;
}

int Font::getHeight()
{
    return height;
}
int Font::getAscent()
{
    return ascent;
}
bool Font::getRect(unsigned int charCode, GlyphInfo &glyph)
{
    std::map<unsigned int, GlyphInfoBuild *>::iterator it = atlas.find(charCode);

    if(it != atlas.end())
    {
        GlyphInfoBuild *info = it->second;

        glyph = info->glyph;

        return true;
    }

    return false;
}

bool Font::initialize()
{
    TTF_Font *font = TTF_OpenFont(fontPath_.c_str(), fontSize_);

    if (!font)
    {
        std::stringstream ss;
        ss << "Could not open font: " << SDL_GetError();
        Logger::write(Logger::ZONE_ERROR, "FontCache", ss.str());
        return false;
    }

    int x = 0;
    int y = 0;
    int atlasHeight = 0;
    int atlasWidth = 0;
    height = TTF_GetFontHeight(font);
    ascent = TTF_GetFontAscent(font);

    for(unsigned short int i = 32; i < 128; ++i)
    {
        GlyphInfoBuild *info = new GlyphInfoBuild;
        memset(info, 0, sizeof(GlyphInfoBuild));

        color_.a = 255;
        info->surface = TTF_RenderGlyph_Blended(font, i, color_);
        TTF_GetGlyphMetrics(font, i,
        		&info->glyph.minX, &info->glyph.maxX,
        		&info->glyph.minY, &info->glyph.maxY,
        		&info->glyph.advance);

        if(x + info->surface->w >= 1024)
        {
            atlasHeight += y;
            atlasWidth = (atlasWidth >= x) ? atlasWidth : x;
            x = 0;
            y = 0;
        }

        info->glyph.rect.w = info->surface->w;
        info->glyph.rect.h = info->surface->h;
        info->glyph.rect.x = x;
        info->glyph.rect.y = atlasHeight;
        atlas[i] = info;

        x += info->glyph.rect.w;
        y = (y > info->glyph.rect.h) ? y : info->glyph.rect.h;
    }

    atlasWidth = (atlasWidth >= x) ? atlasWidth : x;
    atlasHeight += y;

SDL_Surface *atlasSurface = SDL_CreateSurface(atlasWidth, atlasHeight, SDL_PIXELFORMAT_RGBA32);
    std::map<unsigned int, GlyphInfoBuild *>::iterator it;
    for(it = atlas.begin(); it != atlas.end(); it++)
    {
        GlyphInfoBuild *info = it->second;
        SDL_BlitSurface(info->surface, NULL, atlasSurface, &info->glyph.rect);
        SDL_DestroySurface(info->surface);
        info->surface = NULL;
    }
    SDL_LockMutex(SDL::getMutex());

    texture = SDL_CreateTextureFromSurface(SDL::getRenderer(monitor_), atlasSurface);
    SDL_SetTextureBlendMode(texture, SDL_BLENDMODE_BLEND);
    SDL_DestroySurface(atlasSurface);
    SDL_UnlockMutex(SDL::getMutex());

    TTF_CloseFont(font);

    return true;
}



void Font::deInitialize()
{
    if(texture)
    {
        SDL_LockMutex(SDL::getMutex());
        SDL_DestroyTexture(texture);
        texture = NULL;
        SDL_UnlockMutex(SDL::getMutex());
    }

    std::map<unsigned int, GlyphInfoBuild *>::iterator atlasIt = atlas.begin();
    while(atlasIt != atlas.end())
    {
        delete atlasIt->second;
        atlas.erase(atlasIt);
        atlasIt = atlas.begin();
    }

}


