piece: day
The last engineer stopped everything a dead hero could still do, and that part works in the game (its report: `work/T008/software_report.md`). It stopped at one question, and the design answers it. "Wait advances time until someone finds the body and returns it for revival" (GDD lines 46-47), and "the same healer revives a returned body for gold" (line 326). So:

1. After Wait, the days pass, the body is found, and the hero wakes at the healer's house in town, alive, with their gear. The healer's price comes out of the gold on the body. If there is less than the price, the healer (WITHDRAWN December 25, 12:57 PM: the lead ruled on December 24 that the body waits until the fee is paid). Whatever `ReviveCharacter` already does about the lost point of Constitution and the small chance of a final death stays as it is. One line tells the player what happened: how many days passed and what it cost.
2. The page that offers Wait and Switch shows only its words in `Saved/Screenshots/T008/death_page.png`. Take a new picture. If a player cannot see the buttons, mend that.
3. Play it once with `Tests/t008_fallen_test.py`: the hero dies, E at a chest does nothing, Wait, awake in town, walk, down again, open a chest. A door and a chest work as in `Tests/t008_chest_look.py`.

Write your report to `work/T008/software_report_fallen_2.md`. The chests had the wrong size until 10:25 AM; build before you test.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
