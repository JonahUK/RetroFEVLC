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

#include "Sound.h"
#include "../SDL.h"

#include "../Utility/Log.h"

Sound::Sound(std::string file, std::string altfile)
    : file_(file)
    , audio_(NULL)
{
    if (!allocate())
    {
        file_ = altfile;
        if (!allocate())
        {
            Logger::write(Logger::ZONE_ERROR, "Sound", "Cannot load " + file_);
        }
    }
}

Sound::~Sound()
{
    free();
}

void Sound::play()
{
    if (audio_ == NULL)
    {
        return;
    }

    MIX_Track *track = NULL;

    for (std::vector<MIX_Track *>::iterator it = tracks_.begin();
         it != tracks_.end(); ++it)
    {
        if (!MIX_TrackPlaying(*it))
        {
            track = *it;
            break;
        }
    }

    if (track == NULL)
    {
        MIX_Mixer *mixer = SDL::getMixer();

        if (mixer == NULL)
        {
            return;
        }

        track = MIX_CreateTrack(mixer);

        if (track == NULL)
        {
            return;
        }

        if (!MIX_SetTrackAudio(track, audio_))
        {
            MIX_DestroyTrack(track);
            return;
        }

        tracks_.push_back(track);
    }

    MIX_PlayTrack(track, 0);
}

bool Sound::free()
{
    for (std::vector<MIX_Track *>::iterator it = tracks_.begin();
         it != tracks_.end(); ++it)
    {
        MIX_DestroyTrack(*it);
    }

    tracks_.clear();

    if (audio_ != NULL)
    {
        MIX_DestroyAudio(audio_);
        audio_ = NULL;
    }

    return true;
}

bool Sound::allocate()
{
    MIX_Mixer *mixer = SDL::getMixer();

    if (mixer == NULL)
    {
        return false;
    }

    if (audio_ == NULL)
    {
        audio_ = MIX_LoadAudio(mixer, file_.c_str(), true);

        if (audio_ == NULL)
        {
            return false;
        }
    }

    if (tracks_.empty())
    {
        MIX_Track *track = MIX_CreateTrack(mixer);

        if (track == NULL)
        {
            MIX_DestroyAudio(audio_);
            audio_ = NULL;
            return false;
        }

        if (!MIX_SetTrackAudio(track, audio_))
        {
            MIX_DestroyTrack(track);
            MIX_DestroyAudio(audio_);
            audio_ = NULL;
            return false;
        }

        tracks_.push_back(track);
    }

    return true;
}

bool Sound::isPlaying()
{
    for (std::vector<MIX_Track *>::iterator it = tracks_.begin();
         it != tracks_.end(); ++it)
    {
        if (MIX_TrackPlaying(*it))
        {
            return true;
        }
    }

    return false;
}
