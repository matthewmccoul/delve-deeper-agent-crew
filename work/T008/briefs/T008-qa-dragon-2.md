piece: dragon

The lead's words, exactly:

> * Tell the team to make a new dragon like the one in the 3d modeling plan, and to put it next to the dungeon entrance, out of the way of the arch 
> * give it dialog that tells knock knock jokes, where E progresses the dialog between the two. it starts with "knock knock" from the dragon, "who's there?" from the player, "[setup" from the dragon, "[setup], who" from the player, "[punchline!]", from the dragon, who waits 2 seconds then breathes 35% opacity fire into the air.
> * the team uses the 3d modeling pipeline information to make this happen, it does not work from memory or guesses unless the guide does not have answers. the 3d modeling guide is key. this includes rigging and animation. if answers are absolutely not there, the fact-finders, especially research team, are the way forward. the guide probably has everything.

From the Producer, and not from the lead: you sent the dragon back because one run did not show four things (`work/T008/reviews/qa-dragon.md`). The Software Engineer has made a new run that shows them: `work/T008/software_report_sw-dragon-show.md` names its folder. The five joke lines already passed, and they are not looked at again. Read that run's results and look once at its pictures. You do not need to run the test again, unless the evidence is missing. Check the four things: 2 seconds from the punchline to the fire breath starting (the flame shows about 1 second later, after the head goes back), fire at 35% opacity, no fire while it idles, and the dragon beside the entrance and clear of the arch. The two punchlines that end in a question mark are jokes that only work as questions, and the Critic approved them, so they stay.

The Systems Analyst read your send-back (`work/T008/analysis/dragon_qa_send_back.md`). Two things from it. A measured time within a quarter second of 2 is 2 seconds. And the 2 seconds end when the dragon starts to breathe, which begins with its head going back; the crew settled that, so the flame showing about a second later is not a fault. Write down both times if the run has them.

Write to `work/T008/reviews/qa-dragon-2.md` and end your reply with one line: `REVIEW: approve` or `REVIEW: reject - <why>`.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together. When in doubt, lean on the fact-finders.
