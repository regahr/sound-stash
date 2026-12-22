# Sound studio playbook

How I put sound on short product films (Instagram Reels, 8 to 32 seconds). Written from three films: what worked,
what failed, and what I do now.

## Who does what

- I make the music in an AI music tool, from a prompt.
- Effects come from real CC0 recordings.
- Code does the arranging: cut, place, duck, set loudness, put it on the film.
- An ear does the judging. Mine was Gemini, watching the whole film. I have the last word.

Code cannot hear. A level meter is not a listen. Never claim a listen you could not do. If nobody has heard a file,
write "nobody has listened".

## The flow

1. **Lock the picture.** Get the film and a list of what happens, second by second.
2. **Plan with the ear first.** Send the film and a draft plan ([prompt](../prompts/planning.md)). On the third film
   this cut the noise before I had built any of it.
3. **Music** from a timeline prompt ([pattern](../prompts/music-timeline.md)). Make two or three takes.
4. **Effects** from real recordings. Read the licence on each sound's own page and save what you read.
5. **Arrange** in code. Render a draft on the film.
6. **Review** ([prompt](../prompts/review.md)). Every review ends with a verdict: KEEP, TUNE or REMAKE, and then
   "ship it" or "not yet".
7. Fix and go back to 6 until it says ship it.

## The verdict rule

"Sounds nice, maybe a bit busy" gives me nothing to do. So every reviewer must pick.

- **KEEP**: leave it.
- **TUNE**: say when, what is wrong, and exactly what to change.
- **REMAKE**: for music, a new request. For an effect, what the real sound should be, so it can be found.

A bad effect gets a new recording. A take judged REMAKE gets a better prompt. Do not polish a weak take in code and
hope: the reshape only works on paper. Small moves on a good take are fine.

## Timing

- **Follow the picture, not the reviewer's rounded times.** And not the storyboard table either.
- **Check the real frame of a big moment.** On the third film the table said the split was at 25.20 s. The frames said
  25.03. I moved the snap and the music's lift to 25.03, and the review confirmed both landed on the flash.
- **Put the sound where things touch, not where they start to move.** A token starting to travel is silent. The tap
  belongs where it arrives.
- **Trim every short sound so its hit is about 10 ms in.** Then the time in the cue list is the time you hear. Before I
  did this, one tap played 0.18 s late and a stone landing 0.31 s late.
- **When the picture changes, move the cues.** Old times on a new cut are wrong times.

## What makes it sound good

- **Fewer effects for a calm film.** My plan for the third film was too busy. The review cut a pop, a set of ticks, a
  shimmer and a low swell. Every extra click cheapens a calm film.
- **Let one signature sound lead.** For an AI tutor that draws to explain, it was the pencil.
- **Give the music its own moments.** Decide which stretches are music alone and which an effect leads.
- **Duck only for the effects that carry the story.** Typing, a click, the pencil, a drain. A couple of dB is enough.
  Where only the middle clashes, dip only the middle.
- **A breath of near silence before the one lift.** Drop the music right before the big moment, then let it back in
  whole. One lift per film.
- **A human voice on a mannequin breaks the illusion.** I used a real man straining for a mannequin lifting a stone.
  The review said it must go. Cloth and stone did the job without him.
- **Test on a phone speaker's terms.** It loses the low end and makes the top harsh. Give a low thud something higher
  to be heard by, and roll off scratchy highs.
- **A little room under everything.** Digital silence sounds broken.
- **Close the end.** A short fade so the last frame is quiet, not chopped.

## Effects from real recordings

- My first effects were made in code. The review asked for the drilling, carving and fire to be rebuilt. Real
  recordings replaced them.
- When the exact sound does not exist, use a stand-in and write down that it is one. Cinder block stood in for flint,
  wood rubbing on wood for a fire drill, two mouth blows for blowing on tinder.
- Take CC0 only, or a licence you are ready to credit. If a sound was made from someone else's clip and you have not
  checked that clip, leave it out.
- Never write over an older cue. Make a new file, so you can go back.

## Caveats I accept, and say out loud

- **Preview quality.** Freesound needs a login for originals. I used the public 128 kbps mp3 previews. Fine for short
  effects under music, not master quality.
- **Content ID is not checked.** The risk is low for CC0 recordings. Nobody can promise zero.
- **AI music has its own terms.** Read the tool's terms before you post.

## Talking to the ear

- A prompt goes alone, with nothing around it, so it can be pasted as is.
- Say what changed since the last round. Then the reviewer can check it.
- Save each answer word for word. Pasted tables can get lost, so ask again if something points at one.
