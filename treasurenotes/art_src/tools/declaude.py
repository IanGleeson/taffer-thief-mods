p='design.py'; s=open(p).read()
def block(i):
    a = s.index("dict(id='%s'" % i)
    nxt = s.find("\ndict(id=", a + 5)
    return a, (nxt if nxt >= 0 else s.index("\n]", a))
def settext(i, txt):
    global s
    a, b = block(i); seg = s[a:b]
    t = seg.index("text="); end = seg.rindex("),")
    s = s[:a] + seg[:t] + 'text=' + repr(txt) + seg[end:] + s[b:]
def setdesc(i, d):
    global s
    a, b = block(i); seg = s[a:b]
    x = seg.index('desc="'); y = seg.index('"', x + 6)
    s = s[:a] + seg[:x] + 'desc=' + '"' + d + '"' + seg[y + 1:] + s[b:]
T = {
 '2a': "Wilf -\nSarge sez he never leaves his post but I seen him up in the rafters over the throne room twice now and he never come through no door. Benny thinks its summat to do with them big B banners, the one up the roof garden specially. I aint going up there to look, its your turn on the upper walk anyhow.\nHobbs",
 '2b': "Bafford's last captain of the guard worried about the sewers more than the new one does.\n\nGo down the manhole on the south street and follow the water till you reach a wooden door. The room past it is flooded. A servant lost a good necklace down there and nobody has been in to fetch it. There's a switch on the wall in that room that raises the gate toward the well house, if you want another way up, but there's a guard by the well.",
 '3a': "Brother Keybond,\nOur search for the jackblade Nammon availeth naught. Brother Carpenter swears he heard scratching behind the wall of the west guard post, low down near the floor. The brothers say rats. Yet the evidence box is lighter by fourscore coins and a key. I await thy word ere we break the wall.\n Brother Tallow",
 '3b': "Past the broken bridge in the old mines there's a cave with two of the Hammers' coil towers in it, still humming. Up near the roof a ring of ledges runs round the walls, rotten and broken in places. Jory dropped a gold nugget up there the night the dead came out and none of us went back for it. The gaps are shortest on the east side. You'll have to jump them, and there's dead men walking about down below.",
 '4a': "Cather reckons this was some Hammer saint buried in gold, and that he's been pulled apart and spread about the halls. He says he saw an arm near the cave hall and a leg by the stairs, and another piece went in the water under the ladder bridge. The rest is supposed to be down by his coffin under the graves. I don't care about saints, I want the Horn.\nIf there's a font down there too, I never found it.",
 '4b': "Under the room with the three pillars there's a smaller chamber. There's a stone face set in the north wall with two gems for eyes, and it shoots at anyone who walks in front of it. Go down by rope through the hole in the floor above and keep to the sides. There's a chest behind the far pillar with rope arrows in it, which you'll need to get back up.",
 '4c': "North vault. Pool by the coffin room runs on under the floor. Went in at the far pool, swam under, kept right where it splits. Came up in a closed room with two chests on stands facing each other. Holes in the walls between them like mouths. Didn't touch the chests. Ask Sutter about it.\n C.",
 '5a': "Lisse,\nThe Sir has lost his signet ring AGAIN and Joe says he's in a black mood over it. It'll be on the bedroom floor where he kicks his boots off, in front of the foot locker, same as last time. I saw it when I took his tea up but I didn't dare bend down for it with him sat there.\n\nYou go, you're smaller. And don't touch the bell-pull by the bed whatever you do.\n  Mina",
 '6a': "My cousin did a season in Constantine's gardens. He told me there's two stone pillars out there with faces carved on them, and one of the faces has a tongue you can move.\n\nHe went for a swim after that and came back with a coin near as big as a cartwheel. He won't tell me where he got it.",
 '6b': "Rolf,\nOld Pim says the master won't drink out of anything on the shelves in the bar. He keeps his good cups put away somewhere behind the counter. If you're down there tonight anyway you could have a look. Put them back after.\n  T.",
 '6c': "To whoever does the east sitting room upstairs. The master wants that fire kept up all night, so don't let it go out. When it burns low there's something shining up inside the chimney. I don't know what it is, I wasn't going to reach in. Don't touch the chest in that room, Edgar got a dart in the hand off it.",
 '7a': "The foolish old man who owns the Serpentyle Torc lives on a barren sidestreet west of the Cathedral Street drawbridge. He would not sell it at any price. He says it is the custom of his people to give such a gift to a bride, and he is seventy years old.\nI mean to have it taken instead. He keeps it upstairs in a chest beside his bed, and he leaves the key to his front door under the mat on his porch. I saw him do it.\nI am told the dead walk that part of the city now, his house included.",
 '7b': "The Watchman's Grave still stands off Market Street, in a walled yard across from the old armoury. In my day our lot left a coin on it before a job, for luck.\n\nThe gate's no use now. Go up through the armoury to the top floor and jump the street to the little door on the ledge. Mind the spiders in the lodge by the grave. We always reckoned there was something worth having kept upstairs in there.",
 '9a': "Sangar's porters cached their spoils behind the dark gate above the river before they went down into the old city: a gold plate, a goblet and some arrows. The walls are capped and cannot be climbed, so go over the gate itself and drop inside. Do it before you take the Keepers' door under the water, for I am told the way back up is closed once you are through.\n B.G.",
 '9b': "We passed through the square of the great idol today. I saw something glint on one of the low flat roofs, and there was silver on a shelf in the house beside it.\nAeric would not let us stop. We carry the Talisman and nothing else, he says.",
 '9c': "For Bram Gervaisius.\nTwo of the masks lie on the stage of the theatre in the civic halls, where the players left them. The third hangs between the braziers in the upper hall of the palace. You will need a rope to get up to the balcony.\n\nBram pays only for the masks he asked for in his letter, so keep the letter with you.\n S.",
 '10a': "Brother Sachelman,\nThis week it fell to me to sweep the tombs in the graveyard, and I must confess a sin. Each of the five brothers laid there, Wainwright, Mason, Dale, Terrence and Father Theol, lies with a vase of gold at his side, and I have looked upon them with envy.\nPray for me.\n Novice Petrus",
 '10b': "Pilgrims leave offerings at the foot of the big hammer just inside the temple gate, mostly copper. A merchant left a hammer of solid gold there last spring and the brothers haven't moved it since. It's on the plinth under the head of the big hammer. The gate guards are there day and night.",
 '11a': "Remember: the Prior's good cup is where no fire has been lit since autumn, and the oven crystals are where the novices cannot reach them. Fetch both before Brother Prior asks.\n  Cook",
 '11b': "Before the cathedral fell I mended the lead on its roof. Two narrow beams run over the nave from the attics, and halfway along the east one there's a gem one of the novices hid up there. From the beam over the main doors you can drop to the ledge below, where somebody left a gold hammer in the west window. The nave below is full of the walking dead now.",
 '11c': "When we bury a brother we leave a little gold hammer at his feet, as is proper. Two lie out there now, at the far corners of the cemetery.\n\nThe light is poor out there in the evenings and I nearly trod on one myself.\n Brother Gravedigger",
 '12a': "If you read this you got out of the cell too.\nAcross from this balcony, high up in the cave wall, the beasts keep a nook with a dead man's kit in it. Gold and arrows and the like. I couldn't reach it. A rope in the beams and a swing might do it.\nDon't fall in with the big green thing below.",
 '12b': "The spiders take shiny things up onto the ceiling. In the low red tunnel to the south, where it gets tall again, turn round and look up. There's silver up there.\n\nI could not reach it. My hands shake too much now.",
 '13a': "Brother Sanct,\nThou hast left thy purse lying upon the carpet of thy cell again, before the flower pot. I saw it through the door ere I locked it for thee. Thy cell is the first on the east corridor, coming from the dining hall. It is purple, upon a purple carpet, and I near missed it myself.\n Brother Martus",
 '15a': "Downwinders don't come in by the Fancy's front stair. Watch one long enough and you'll see him stop at the roulette table past the guard post and give the wheel a turn, though he never puts a coin down.",
 '15b': "Davey,\nI stuck the stone and a tonic behind the tapestry in the rug hall, south wall, for after the job. If I don't come back, cut it down and they're yours. Don't let Magrin see you do it.\n  Sid",
 '15c': "Thom's got Lord Randall's bracelet, everybody says so, but nobody's found it in his room. He sits by that fire pit of his half the night and won't let anyone else near it. Gilly swears she saw him lift a stone out of the floor next to it once.",
 '16a': "Old Verlin the librarian keeps a secret study at the top of the upper library stair. The wall there looks bare.\n\nOne of the books on the slanted case beside it isn't a book. Press it and the wall opens. His reading glasses are in there, and a gold cup. There's a lever inside to shut it again.",
 '16b': "To the night turnkey,\nThe captain's private stash is in the little room off the south side of the ring corridor. The door looks like wall. Don't go in.\n\nIf the trapdoor up in the maze rattles, it's the gardeners using the old ladder. The captain says to leave them be.",
 '16c': "Maddie,\nYou'll not believe it, there's gold in our room! Look up next time you come in through our door. I can't reach it and I'm not asking the Captain for a ladder.\n  Bess",
 '17a': "Carmella never went to meet him.\n\nLord B. waited on the second floor promenade half the night, then left his present at the feet of the Muse on the east side, up on the ledge. A gold nugget. Nobody's been up to get it.",
 '17b': "When the Lady took the house and turned us out, I hid four bottles of the old master's best in her cellar. One is on the top rack in the west bay; you'll need a crate to reach it. One is on the bottom rack in the east bay. One is on the floor of the low passage along the south wall, and the last is up on the ledge in the middle bay next to a crate.\nThey're worth fifty apiece.",
}
for k, v in T.items(): settext(k, v)
D = {
 '2b': "Directions to a flooded room in the sewers by Lord Bafford's manor, with a rough plan.",
 '3b': "Something a miner left behind in the Cragscleft mines, and how to reach it.",
 '4b': "Advice on a dangerous chamber deep in the Bonehoard.",
 '6a': "A story about Constantine's gardens, from a fence whose cousin worked there.",
 '7b': "How to get into the Watchman's Grave, where thieves used to leave a coin for luck.",
 '9a': "Bram Gervaisius writes about the dark gate above the river.",
 '10b': "About an offering at the great hammer in the Hammer temple.",
 '11b': "A roofer's directions to the beams over the cathedral nave.",
 '15a': "How the Downwinders get past the Overlord's Fancy.",
 '16a': "Where the Central Library's librarian keeps his private study.",
 '17b': "Where four bottles of good wine are hidden in the Opera House cellar.",
}
for k, v in D.items(): setdesc(k, v)
open(p,'w').write(s); print('ok', len(T), len(D))
