Subject: Re: NetMorph: inhibition stops recall (follow-up)

Hi Randal,

Here is the follow-up on inhibition. In short: feedback inhibition through the grown interneurons does stop recall. It does so after the memory has fired, which is your point, and we used no short-term depression.

What we tested (NES, two grown networks, s77777 with a 16-cell memory and s66666 with a 17-cell memory):
- The excitatory memory block was set within the caps (pair <= 2.5 nS, member input <= 49.5 nS).
- Memory members drive a selected set of 8-10 grown interneurons, and those interneurons inhibit every pyramid, with Int->Pyr pairs at the 6.86 nS cap.

Results (exploratory; a confirmation run on new cues is [in progress / CONFIRM RESULT]):
- 75% cues: 6/6 complete and stop on both networks.
- 50% cues: 4-6/6 complete and stop on s77777, and 4-5/6 on s66666.
- Stop time: activity ends at a median of 10-17 ms after onset. Interneurons fire first at 4-6 ms.
- 25% cues, single-cell cues, unrelated cues and blank trials: nothing recalled (0 of 16 events per network).
- With GABA turned off, the same design and cues reverberate in every completing event, to a median of 340-390 ms. Inhibition is what stops it.

Caveats:
- The passing designs needed 5-11% less recurrent excitation than our first design. With the full design, inhibition stopped only about half the events.
- On s77777, total GABA onto the most-inhibited member reaches 75.9 nS. If the 49.5 nS per-cell cap also applies to inhibitory input, s77777 fails (we tested this). s66666 passes under the strict reading.
- Recall from 50% cues is near the edge on s66666: 10-16 of 17 members fire.
- The tests use 6 events per cue type and one memory per network.

Question: does the per-cell 49.5 nS cap apply to inhibitory (GABA) input as well?

John
