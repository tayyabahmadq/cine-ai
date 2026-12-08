"""Curated expansion toward a 500-title IMDb-backed directory.

Format: "Title|Year|movie|Genre1,Genre2,..." (or |series|).
Enriched by tools/enrich_catalog.py with real IMDb IDs, ratings, cast and
poster art (IMDb suggestion API + IMDb ratings dataset) and Wikipedia plots.
"""

EXTRA = """
Casablanca|1942|movie|Drama,Romance,War
Citizen Kane|1941|movie|Drama,Mystery
The Wizard of Oz|1939|movie|Fantasy,Adventure,Family
Gone with the Wind|1939|movie|Drama,Romance,History
Singin' in the Rain|1952|movie|Comedy,Romance,Musical
12 Angry Men|1957|movie|Drama,Crime
Vertigo|1958|movie|Thriller,Mystery,Romance
Psycho|1960|movie|Horror,Thriller,Mystery
The Good, the Bad and the Ugly|1966|movie|Western,Adventure
2001: A Space Odyssey|1968|movie|Sci-Fi,Adventure,Mystery
The Graduate|1967|movie|Drama,Romance,Comedy
Bonnie and Clyde|1967|movie|Crime,Drama
Once Upon a Time in the West|1968|movie|Western,Drama
The Godfather Part II|1974|movie|Crime,Drama
Chinatown|1974|movie|Mystery,Crime,Drama
Rocky|1976|movie|Drama,Sports
Taxi Driver|1976|movie|Drama,Crime
Network|1976|movie|Drama
Annie Hall|1977|movie|Comedy,Romance
Close Encounters of the Third Kind|1977|movie|Sci-Fi,Drama
Apocalypse Now|1979|movie|War,Drama
Mad Max|1979|movie|Action,Sci-Fi
The Great Escape|1963|movie|War,Adventure
The Bridge on the River Kwai|1957|movie|War,Drama
Lawrence of Arabia|1962|movie|Adventure,Drama,War
Ben-Hur|1959|movie|Drama,Adventure
Spartacus|1960|movie|Drama,Adventure,History
Cleopatra|1963|movie|Drama,Romance,History
Some Like It Hot|1959|movie|Comedy,Romance
Sunset Boulevard|1950|movie|Drama,Mystery
All About Eve|1950|movie|Drama
The Third Man|1949|movie|Mystery,Thriller,Crime
Double Indemnity|1944|movie|Crime,Thriller,Drama
The Maltese Falcon|1941|movie|Mystery,Crime
Notorious|1946|movie|Thriller,Romance,Mystery
Rear Window|1954|movie|Thriller,Mystery
North by Northwest|1959|movie|Thriller,Adventure,Mystery
To Kill a Mockingbird|1962|movie|Drama,Crime
The Sound of Music|1965|movie|Musical,Family,Drama
Mary Poppins|1964|movie|Family,Fantasy,Musical
It's a Wonderful Life|1946|movie|Drama,Family,Fantasy
Mr. Smith Goes to Washington|1939|movie|Drama,Comedy
Stagecoach|1939|movie|Western,Adventure
Rio Bravo|1959|movie|Western,Adventure
High Noon|1952|movie|Western,Drama
The Searchers|1956|movie|Western,Adventure
Unforgiven|1992|movie|Western,Drama,Crime
Dances with Wolves|1990|movie|Adventure,Drama,Western
Seven Samurai|1954|movie|Action,Drama
Rashomon|1950|movie|Crime,Drama,Mystery
Tokyo Story|1953|movie|Drama
Ikiru|1952|movie|Drama
Late Spring|1949|movie|Drama
Floating Weeds|1959|movie|Drama
The Seventh Seal|1957|movie|Drama,Fantasy
Wild Strawberries|1957|movie|Drama
Fanny and Alexander|1982|movie|Drama
Cinema Paradiso|1988|movie|Drama,Romance
Life Is Beautiful|1997|movie|Comedy,Drama,War
The Great Beauty|2013|movie|Drama
The Pianist|2002|movie|Drama,Biography,War
Downfall|2004|movie|War,Drama,Biography
The White Ribbon|2009|movie|Drama,Mystery
The Lives of Others|2006|movie|Drama,Thriller
Run Lola Run|1998|movie|Thriller,Action
Amores Perros|2000|movie|Crime,Drama
City of God|2002|movie|Crime,Drama
Central Station|1998|movie|Drama
The Secret in Their Eyes|2009|movie|Crime,Drama,Mystery
A Fantastic Woman|2017|movie|Drama
Roma|2018|movie|Drama
Pan's Labyrinth|2006|movie|Fantasy,Drama,War
Amelie|2001|movie|Comedy,Romance
The Intouchables|2011|movie|Comedy,Drama,Biography
A Very Long Engagement|2004|movie|Romance,Drama,War
The Artist|2011|movie|Comedy,Romance,Drama
Blue Is the Warmest Colour|2013|movie|Romance,Drama
The Class|2008|movie|Drama
The Hunt|2012|movie|Drama
Another Round|2020|movie|Comedy,Drama
The Girl with the Dragon Tattoo|2009|movie|Thriller,Crime,Drama
Let the Right One In|2008|movie|Horror,Drama,Romance
A Separation|2011|movie|Drama
The Salesman|2016|movie|Drama
Taste of Cherry|1997|movie|Drama
The Lunchbox|2013|movie|Drama,Romance
RRR|2022|movie|Action,Drama,History
Baahubali: The Beginning|2015|movie|Action,Fantasy,Adventure
Baahubali 2: The Conclusion|2017|movie|Action,Fantasy,Drama
Dangal|2016|movie|Drama,Biography,Sports
Lagaan|2001|movie|Drama,Sports,Musical
3 Idiots|2009|movie|Comedy,Drama
PK|2014|movie|Comedy,Drama,Sci-Fi
Bajrangi Bhaijaan|2015|movie|Drama,Adventure,Family
Drishyam|2015|movie|Thriller,Drama,Mystery
Andhadhun|2018|movie|Thriller,Comedy,Crime
Tumbbad|2018|movie|Horror,Fantasy,Drama
Hero|2002|movie|Action,Adventure,Fantasy
House of Flying Daggers|2004|movie|Action,Romance,Adventure
Kung Fu Hustle|2004|movie|Action,Comedy,Fantasy
Shaolin Soccer|2001|movie|Comedy,Sports,Action
The Grandmaster|2013|movie|Action,Drama,Biography
Ip Man|2008|movie|Action,Drama,Biography
Train to Busan|2016|movie|Action,Horror,Thriller
The Handmaiden|2016|movie|Romance,Thriller,Drama
The Host|2006|movie|Horror,Drama,Sci-Fi
Snowpiercer|2013|movie|Action,Sci-Fi,Drama
Okja|2017|movie|Adventure,Drama,Sci-Fi
Decision to Leave|2022|movie|Mystery,Romance,Thriller
Burning|2018|movie|Drama,Mystery
Mother|2009|movie|Drama,Thriller,Mystery
The Chaser|2008|movie|Thriller,Crime,Drama
Battle Royale|2000|movie|Action,Thriller,Drama
Departures|2008|movie|Drama
The Wind Rises|2013|movie|Animation,Drama,Biography
Nausicaa of the Valley of the Wind|1984|movie|Animation,Fantasy,Adventure
Castle in the Sky|1986|movie|Animation,Fantasy,Adventure
Ponyo|2008|movie|Animation,Fantasy,Family
Whisper of the Heart|1995|movie|Animation,Romance,Drama
The Girl Who Leapt Through Time|2006|movie|Animation,Romance,Sci-Fi
5 Centimeters per Second|2007|movie|Animation,Romance,Drama
My Neighbor Totoro|1988|movie|Animation,Fantasy,Family
Princess Mononoke|1997|movie|Animation,Fantasy,Adventure
Howl's Moving Castle|2004|movie|Animation,Fantasy,Romance
Grave of the Fireflies|1988|movie|Animation,Drama,War
Akira|1988|movie|Animation,Sci-Fi,Action
Ghost in the Shell|1995|movie|Animation,Sci-Fi,Action
Perfect Blue|1997|movie|Animation,Thriller,Mystery
The Exorcist|1973|movie|Horror,Drama
Halloween|1978|movie|Horror,Thriller
Friday the 13th|1980|movie|Horror,Thriller
A Nightmare on Elm Street|1984|movie|Horror,Thriller
Scream|1996|movie|Horror,Thriller,Mystery
The Ring|2002|movie|Horror,Mystery,Thriller
The Grudge|2004|movie|Horror,Thriller
Saw|2004|movie|Horror,Thriller,Mystery
Hostel|2005|movie|Horror,Thriller
The Babadook|2014|movie|Horror,Drama,Mystery
The Witch|2015|movie|Horror,Drama,Mystery
Insidious|2010|movie|Horror,Mystery,Thriller
Sinister|2012|movie|Horror,Mystery,Thriller
The Purge|2013|movie|Horror,Thriller,Drama
Nope|2022|movie|Horror,Sci-Fi,Mystery
The Invisible Man|2020|movie|Horror,Sci-Fi,Thriller
It Chapter Two|2019|movie|Horror,Drama,Thriller
The Lighthouse|2019|movie|Horror,Drama,Mystery
The Nun|2018|movie|Horror,Mystery
The Conjuring 2|2016|movie|Horror,Mystery
Annabelle|2014|movie|Horror,Mystery
Lights Out|2016|movie|Horror,Thriller
The Menu|2022|movie|Comedy,Thriller,Horror
Smile|2022|movie|Horror,Thriller
M3GAN|2022|movie|Horror,Sci-Fi,Thriller
Five Nights at Freddy's|2023|movie|Horror,Thriller,Mystery
The Addams Family|1991|movie|Comedy,Fantasy,Family
Addams Family Values|1993|movie|Comedy,Fantasy,Family
Ghostbusters|1984|movie|Comedy,Fantasy,Sci-Fi
Ghostbusters II|1989|movie|Comedy,Fantasy,Sci-Fi
Beetlejuice|1988|movie|Comedy,Fantasy,Horror
The Terminator|1984|movie|Sci-Fi,Action,Thriller
Aliens|1986|movie|Sci-Fi,Action,Thriller
Blade Runner|1982|movie|Sci-Fi,Thriller,Drama
E.T. the Extra-Terrestrial|1982|movie|Sci-Fi,Family,Adventure
The Thing|1982|movie|Horror,Sci-Fi,Mystery
Scarface|1983|movie|Crime,Drama
Amadeus|1984|movie|Drama,Biography,History
The Karate Kid|1984|movie|Drama,Sports,Family
Back to the Future Part II|1989|movie|Sci-Fi,Adventure,Comedy
Back to the Future Part III|1990|movie|Sci-Fi,Adventure,Western
Who Framed Roger Rabbit|1988|movie|Animation,Fantasy,Comedy,Mystery
Die Hard|1988|movie|Action,Thriller
Die Hard 2|1990|movie|Action,Thriller
Lethal Weapon|1987|movie|Action,Crime,Thriller
Predator|1987|movie|Action,Sci-Fi,Thriller
RoboCop|1987|movie|Sci-Fi,Action,Crime
The Fly|1986|movie|Horror,Sci-Fi,Drama
Top Gun|1986|movie|Action,Drama
Platoon|1986|movie|War,Drama
Full Metal Jacket|1987|movie|War,Drama
Good Morning, Vietnam|1987|movie|Comedy,Drama,War
Rain Man|1988|movie|Drama
Stand by Me|1986|movie|Drama,Adventure,Family
The Princess Bride|1987|movie|Fantasy,Adventure,Romance,Comedy
Edward Scissorhands|1990|movie|Fantasy,Romance,Drama
Batman|1989|movie|Action,Crime,Thriller
Batman Returns|1992|movie|Action,Crime,Fantasy
Dick Tracy|1990|movie|Crime,Adventure,Comedy
Hook|1991|movie|Adventure,Fantasy,Family
The Fugitive|1993|movie|Action,Thriller,Crime
Speed|1994|movie|Action,Thriller
Point Break|1991|movie|Action,Crime,Thriller
Mrs. Doubtfire|1993|movie|Comedy,Family
Home Alone|1990|movie|Comedy,Family
Home Alone 2|1992|movie|Comedy,Family
The Sandlot|1993|movie|Family,Comedy,Drama
A Few Good Men|1992|movie|Drama,Thriller
Scent of a Woman|1992|movie|Drama
Philadelphia|1993|movie|Drama
The Remains of the Day|1993|movie|Drama,Romance
Apollo 13|1995|movie|Drama,Adventure,History
Braveheart|1995|movie|War,Drama,History
The Usual Suspects|1995|movie|Crime,Thriller,Mystery
Heat|1995|movie|Crime,Thriller,Drama
Casino|1995|movie|Crime,Drama
The Rock|1996|movie|Action,Thriller
Mission: Impossible|1996|movie|Action,Thriller
Twister|1996|movie|Action,Adventure,Thriller
Independence Day|1996|movie|Sci-Fi,Action,Adventure
Men in Black|1997|movie|Sci-Fi,Action,Comedy
The Fifth Element|1997|movie|Sci-Fi,Adventure,Action
Face/Off|1997|movie|Action,Thriller,Crime
Sleepy Hollow|1999|movie|Horror,Fantasy,Mystery
Galaxy Quest|1999|movie|Comedy,Sci-Fi,Adventure
Office Space|1999|movie|Comedy
American Beauty|1999|movie|Drama
The Talented Mr. Ripley|1999|movie|Thriller,Drama,Crime
Magnolia|1999|movie|Drama
Eyes Wide Shut|1999|movie|Drama,Thriller,Mystery
Memento|2000|movie|Thriller,Mystery,Drama
X-Men|2000|movie|Action,Sci-Fi,Adventure
Crouching Tiger, Hidden Dragon|2000|movie|Action,Adventure,Romance
In the Mood for Love|2000|movie|Romance,Drama
The Iron Giant|1999|movie|Animation,Sci-Fi,Family
Star Wars: Episode I - The Phantom Menace|1999|movie|Sci-Fi,Adventure
Star Wars: Episode II - Attack of the Clones|2002|movie|Sci-Fi,Adventure,Action
Star Wars: Episode III - Revenge of the Sith|2005|movie|Sci-Fi,Adventure,Action
Solo: A Star Wars Story|2018|movie|Sci-Fi,Adventure,Action
Star Wars: The Last Jedi|2017|movie|Sci-Fi,Adventure,Action
Star Wars: The Rise of Skywalker|2019|movie|Sci-Fi,Adventure,Action
Harry Potter and the Chamber of Secrets|2002|movie|Fantasy,Adventure,Family
Harry Potter and the Prisoner of Azkaban|2004|movie|Fantasy,Adventure,Drama
Harry Potter and the Goblet of Fire|2005|movie|Fantasy,Adventure
Harry Potter and the Order of the Phoenix|2007|movie|Fantasy,Adventure,Drama
Harry Potter and the Half-Blood Prince|2009|movie|Fantasy,Romance,Drama
Harry Potter and the Deathly Hallows Part 1|2010|movie|Fantasy,Adventure,Drama
Harry Potter and the Deathly Hallows Part 2|2011|movie|Fantasy,Adventure,Drama
The Chronicles of Narnia: The Lion, the Witch and the Wardrobe|2005|movie|Fantasy,Adventure,Family
Pirates of the Caribbean: The Curse of the Black Pearl|2003|movie|Adventure,Fantasy,Action
Pirates of the Caribbean: Dead Man's Chest|2006|movie|Adventure,Fantasy,Action
Pirates of the Caribbean: At World's End|2007|movie|Adventure,Fantasy,Action
Madagascar|2005|movie|Animation,Comedy,Adventure
Ice Age|2002|movie|Animation,Comedy,Adventure
Kung Fu Panda|2008|movie|Animation,Action,Comedy
How to Train Your Dragon 2|2014|movie|Animation,Adventure,Action
Despicable Me|2010|movie|Animation,Comedy,Family
The Polar Express|2004|movie|Animation,Family,Fantasy
Chicken Run|2000|movie|Animation,Comedy,Family
The Lego Movie|2014|movie|Animation,Comedy,Adventure
The Lego Movie 2|2019|movie|Animation,Comedy,Adventure
Minions|2015|movie|Animation,Comedy,Family
Despicable Me 2|2013|movie|Animation,Comedy,Family
Despicable Me 3|2017|movie|Animation,Comedy,Family
The Secret Life of Pets|2016|movie|Animation,Comedy,Family
Trolls|2016|movie|Animation,Comedy,Musical
Sing|2016|movie|Animation,Comedy,Musical
Wonder|2017|movie|Drama,Family
The Wild Robot|2024|movie|Animation,Adventure,Drama
Elemental|2023|movie|Animation,Romance,Family
Luca|2021|movie|Animation,Family,Comedy
Turning Red|2022|movie|Animation,Comedy,Family
Onward|2020|movie|Animation,Fantasy,Adventure
Cars|2006|movie|Animation,Comedy,Family
Cars 2|2011|movie|Animation,Action,Comedy
Cars 3|2017|movie|Animation,Drama,Sports
Brave|2012|movie|Animation,Fantasy,Adventure
Incredibles 2|2018|movie|Animation,Action,Adventure
Spider-Man|2002|movie|Action,Adventure,Sci-Fi
Spider-Man 2|2004|movie|Action,Adventure,Sci-Fi
Spider-Man 3|2007|movie|Action,Adventure,Sci-Fi
X2|2003|movie|Action,Sci-Fi,Adventure
X-Men: The Last Stand|2006|movie|Action,Sci-Fi,Adventure
Iron Man 2|2010|movie|Action,Sci-Fi,Adventure
Iron Man 3|2013|movie|Action,Sci-Fi,Adventure
Thor|2011|movie|Action,Fantasy,Adventure
Captain America: The First Avenger|2011|movie|Action,Adventure,War
Avengers: Age of Ultron|2015|movie|Action,Sci-Fi,Adventure
Avengers: Infinity War|2018|movie|Action,Sci-Fi,Adventure
Guardians of the Galaxy Vol. 2|2017|movie|Action,Sci-Fi,Comedy
Black Panther: Wakanda Forever|2022|movie|Action,Sci-Fi,Drama
Doctor Strange in the Multiverse of Madness|2022|movie|Action,Sci-Fi,Horror
Spider-Man: Homecoming|2017|movie|Action,Adventure,Sci-Fi
Spider-Man: Far From Home|2019|movie|Action,Adventure,Sci-Fi
Batman Begins|2005|movie|Action,Crime,Adventure
The Dark Knight Rises|2012|movie|Action,Crime,Drama
Justice League|2017|movie|Action,Fantasy,Adventure
Aquaman|2018|movie|Action,Fantasy,Adventure
Shazam!|2019|movie|Action,Fantasy,Comedy
Suicide Squad|2016|movie|Action,Crime,Fantasy
Deadpool 2|2018|movie|Action,Comedy,Adventure
Logan|2017|movie|Action,Drama,Sci-Fi
X-Men: First Class|2011|movie|Action,Sci-Fi,Adventure
X-Men: Days of Future Past|2014|movie|Action,Sci-Fi,Adventure
The Wolverine|2013|movie|Action,Adventure,Sci-Fi
Venom|2018|movie|Action,Sci-Fi,Thriller
Venom: Let There Be Carnage|2021|movie|Action,Sci-Fi,Thriller
John Wick: Chapter 2|2017|movie|Action,Thriller,Crime
John Wick: Chapter 3 - Parabellum|2019|movie|Action,Thriller,Crime
John Wick: Chapter 4|2023|movie|Action,Thriller,Crime
Mission: Impossible II|2000|movie|Action,Thriller
Mission: Impossible III|2006|movie|Action,Thriller
Mission: Impossible - Ghost Protocol|2011|movie|Action,Thriller
Mission: Impossible - Rogue Nation|2015|movie|Action,Thriller
Mission: Impossible - Fallout|2018|movie|Action,Thriller
Mission: Impossible - Dead Reckoning Part One|2023|movie|Action,Thriller
The Fast and the Furious|2001|movie|Action,Crime
2 Fast 2 Furious|2003|movie|Action,Crime
Fast & Furious|2009|movie|Action,Crime
Fast Five|2011|movie|Action,Crime
The Bourne Identity|2002|movie|Action,Thriller,Mystery
The Bourne Supremacy|2004|movie|Action,Thriller
The Bourne Ultimatum|2007|movie|Action,Thriller
Jason Bourne|2016|movie|Action,Thriller
Quantum of Solace|2008|movie|Action,Thriller
Skyfall|2012|movie|Action,Thriller
Spectre|2015|movie|Action,Thriller
No Time to Die|2021|movie|Action,Thriller,Drama
Kingsman: The Secret Service|2014|movie|Action,Comedy,Thriller
Kingsman: The Golden Circle|2017|movie|Action,Comedy,Thriller
The Equalizer|2014|movie|Action,Thriller,Crime
The Equalizer 2|2018|movie|Action,Thriller,Crime
Nobody|2021|movie|Action,Thriller,Comedy
Terminator: Dark Fate|2019|movie|Sci-Fi,Action,Thriller
Terminator Salvation|2009|movie|Sci-Fi,Action,Thriller
Star Trek|2009|movie|Sci-Fi,Adventure,Action
Star Trek Into Darkness|2013|movie|Sci-Fi,Adventure,Action
Star Trek Beyond|2016|movie|Sci-Fi,Adventure,Action
Star Trek: The Next Generation|1987|series|Sci-Fi,Adventure,Drama
Star Trek: Deep Space Nine|1993|series|Sci-Fi,Drama,Adventure
Star Trek: Voyager|1995|series|Sci-Fi,Adventure,Drama
Star Trek: Discovery|2017|series|Sci-Fi,Drama,Adventure
Star Trek: Strange New Worlds|2022|series|Sci-Fi,Adventure,Drama
The Orville|2017|series|Sci-Fi,Comedy,Adventure
Doctor Who|2005|series|Sci-Fi,Adventure,Drama
Battlestar Galactica|2004|series|Sci-Fi,Drama,War
Stargate SG-1|1997|series|Sci-Fi,Adventure,Action
Stargate Atlantis|2004|series|Sci-Fi,Adventure
The Expanse|2015|series|Sci-Fi,Drama,Thriller
Altered Carbon|2018|series|Sci-Fi,Thriller,Drama
The 100|2014|series|Sci-Fi,Drama,Adventure
Travelers|2016|series|Sci-Fi,Thriller,Drama
3 Body Problem|2024|series|Sci-Fi,Drama,Mystery
Foundation|2021|series|Sci-Fi,Drama,Adventure
For All Mankind|2019|series|Sci-Fi,Drama,History
Silo|2023|series|Sci-Fi,Thriller,Drama
Fallout|2024|series|Sci-Fi,Adventure,Action
Ahsoka|2023|series|Sci-Fi,Adventure,Action
Westworld|2016|series|Sci-Fi,Drama,Thriller
Upload|2020|series|Sci-Fi,Comedy,Drama
Pantheon|2022|series|Animation,Sci-Fi,Drama
Dune: Prophecy|2024|series|Sci-Fi,Drama,Fantasy
Gravity|2013|movie|Sci-Fi,Thriller,Drama
Ad Astra|2019|movie|Sci-Fi,Drama,Adventure
Sunshine|2007|movie|Sci-Fi,Thriller,Drama
Solaris|2002|movie|Sci-Fi,Drama,Mystery
Minority Report|2002|movie|Sci-Fi,Thriller,Action
A.I. Artificial Intelligence|2001|movie|Sci-Fi,Drama,Family
Source Code|2011|movie|Sci-Fi,Thriller,Mystery
The Shape of Water|2017|movie|Fantasy,Romance,Drama
The Green Knight|2021|movie|Fantasy,Adventure,Drama
Poor Things|2023|movie|Comedy,Romance,Sci-Fi
Killers of the Flower Moon|2023|movie|Crime,Drama,History
The Zone of Interest|2023|movie|Drama,History,War
Anatomy of a Fall|2023|movie|Drama,Thriller,Mystery
Aftersun|2022|movie|Drama
The Whale|2022|movie|Drama
All Quiet on the Western Front|2022|movie|War,Drama
The Fabelmans|2022|movie|Drama,Biography
Don't Look Up|2021|movie|Comedy,Sci-Fi,Drama
Licorice Pizza|2021|movie|Comedy,Romance,Drama
The Holdovers|2023|movie|Comedy,Drama
American Fiction|2023|movie|Comedy,Drama
The Farewell|2019|movie|Comedy,Drama
Before Sunset|2004|movie|Romance,Drama
Before Midnight|2013|movie|Romance,Drama
When Harry Met Sally|1989|movie|Romance,Comedy
Sleepless in Seattle|1993|movie|Romance,Comedy
You've Got Mail|1998|movie|Romance,Comedy
Notting Hill|1999|movie|Romance,Comedy,Drama
Four Weddings and a Funeral|1994|movie|Romance,Comedy
Love Actually|2003|movie|Romance,Comedy,Drama
Bridget Jones's Diary|2001|movie|Romance,Comedy,Drama
The Proposal|2009|movie|Romance,Comedy
Call Me by Your Name|2017|movie|Romance,Drama
Moonlight|2016|movie|Drama,Romance
Blue Valentine|2010|movie|Romance,Drama
The Fault in Our Stars|2014|movie|Romance,Drama
A Walk to Remember|2002|movie|Romance,Drama
Twilight|2008|movie|Romance,Fantasy,Drama
The Twilight Saga: New Moon|2009|movie|Romance,Fantasy,Drama
The Twilight Saga: Eclipse|2010|movie|Romance,Fantasy,Action
The Twilight Saga: Breaking Dawn Part 1|2011|movie|Romance,Fantasy,Drama
The Twilight Saga: Breaking Dawn Part 2|2012|movie|Romance,Fantasy,Action
Marriage Story|2019|movie|Drama,Romance
Normal People|2020|series|Romance,Drama
Emily in Paris|2020|series|Comedy,Romance,Drama
The Summer I Turned Pretty|2022|series|Romance,Drama
Heartstopper|2022|series|Romance,Drama,Family
Sex Education|2019|series|Comedy,Romance,Drama
Parks and Recreation|2009|series|Comedy
Brooklyn Nine-Nine|2013|series|Comedy,Crime
The Good Place|2016|series|Comedy,Fantasy
Community|2009|series|Comedy
30 Rock|2006|series|Comedy
The Big Bang Theory|2007|series|Comedy,Romance
How I Met Your Mother|2005|series|Comedy,Romance
Seinfeld|1989|series|Comedy
Frasier|1993|series|Comedy
Cheers|1982|series|Comedy,Romance
Modern Family|2009|series|Comedy,Family
Abbott Elementary|2021|series|Comedy
The Bear|2022|series|Comedy,Drama
Hacks|2021|series|Comedy,Drama
Only Murders in the Building|2021|series|Comedy,Mystery,Crime
Barry|2018|series|Comedy,Crime,Drama
BoJack Horseman|2014|series|Animation,Comedy,Drama
Rick and Morty|2013|series|Animation,Comedy,Sci-Fi
South Park|1997|series|Animation,Comedy
The Simpsons|1989|series|Animation,Comedy,Family
Family Guy|1999|series|Animation,Comedy
Futurama|1999|series|Animation,Comedy,Sci-Fi
Archer|2009|series|Animation,Comedy,Action
Bob's Burgers|2011|series|Animation,Comedy,Family
Attack on Titan|2013|series|Animation,Action,Fantasy
Death Note|2006|series|Animation,Crime,Fantasy
Fullmetal Alchemist: Brotherhood|2009|series|Animation,Action,Fantasy
One Punch Man|2015|series|Animation,Action,Comedy
Demon Slayer: Kimetsu no Yaiba|2019|series|Animation,Action,Fantasy
My Hero Academia|2016|series|Animation,Action,Fantasy
The Promised Neverland|2019|series|Animation,Thriller,Fantasy
Violet Evergarden|2018|series|Animation,Drama,Fantasy
Your Lie in April|2014|series|Animation,Drama,Romance
Erased|2016|series|Animation,Thriller,Mystery
Steins;Gate|2011|series|Animation,Sci-Fi,Thriller
Cowboy Bebop|1998|series|Animation,Sci-Fi,Action
Samurai Champloo|2004|series|Animation,Action,Adventure
Avatar: The Last Airbender|2005|series|Animation,Fantasy,Adventure
The Legend of Korra|2012|series|Animation,Fantasy,Action
Gravity Falls|2012|series|Animation,Comedy,Mystery
Adventure Time|2010|series|Animation,Fantasy,Comedy
Regular Show|2010|series|Animation,Comedy,Fantasy
Steven Universe|2013|series|Animation,Fantasy,Family
She-Ra and the Princesses of Power|2018|series|Animation,Fantasy,Action
Voltron: Legendary Defender|2016|series|Animation,Action,Sci-Fi
Boardwalk Empire|2010|series|Crime,Drama,History
The Knick|2014|series|Drama,History
The Deuce|2017|series|Crime,Drama
The Alienist|2018|series|Crime,Drama,Mystery
The Gilded Age|2022|series|Drama,History
Downton Abbey|2010|series|Drama,History,Romance
Bridgerton|2020|series|Romance,Drama,History
The Great|2020|series|Comedy,Drama,History
The White Lotus|2021|series|Comedy,Drama,Mystery
Euphoria|2019|series|Drama
Big Little Lies|2017|series|Drama,Mystery
The Undoing|2020|series|Drama,Thriller,Mystery
Mare of Easttown|2021|series|Crime,Drama,Mystery
The Killing|2011|series|Crime,Drama,Mystery
The Bridge|2013|series|Crime,Drama,Mystery
Broadchurch|2013|series|Crime,Drama,Mystery
Top of the Lake|2013|series|Crime,Drama,Mystery
Happy Valley|2014|series|Crime,Drama,Thriller
Luther|2010|series|Crime,Thriller,Drama
The Following|2013|series|Crime,Thriller,Mystery
Hannibal|2013|series|Crime,Drama,Horror
Mindhunter|2017|series|Crime,Drama,Thriller
The Blacklist|2013|series|Crime,Thriller,Drama
Person of Interest|2011|series|Sci-Fi,Thriller,Crime
The Mentalist|2008|series|Crime,Drama,Mystery
Monk|2002|series|Crime,Comedy,Mystery
Columbo|1971|series|Crime,Drama,Mystery
Poirot|1989|series|Crime,Drama,Mystery
Midsomer Murders|1997|series|Crime,Drama,Mystery
Death in Paradise|2011|series|Crime,Comedy,Mystery
The Good Wife|2009|series|Drama,Crime
The Good Fight|2017|series|Drama,Crime
Suits|2011|series|Drama,Comedy
Boston Legal|2004|series|Comedy,Drama
Ally McBeal|1997|series|Comedy,Drama,Romance
Grey's Anatomy|2005|series|Drama,Romance
House M.D.|2004|series|Drama,Mystery,Comedy
ER|1994|series|Drama
The Good Doctor|2017|series|Drama
The Stand|2020|series|Horror,Drama,Fantasy
The Walking Dead|2010|series|Horror,Drama,Thriller
Fear the Walking Dead|2015|series|Horror,Drama,Thriller
American Horror Story|2011|series|Horror,Drama,Mystery
The Haunting of Hill House|2018|series|Horror,Drama,Mystery
Wednesday|2022|series|Comedy,Horror,Fantasy
Kingdom|2019|series|Horror,Drama,Fantasy
Crash Landing on You|2019|series|Romance,Drama,Comedy
The Glory|2022|series|Drama,Thriller
Extraordinary Attorney Woo|2022|series|Drama,Comedy
Alice in Borderland|2020|series|Thriller,Mystery,Fantasy
Sacred Games|2018|series|Crime,Thriller,Drama
The Family Man|2019|series|Action,Thriller,Drama
Gomorrah|2014|series|Crime,Drama
The Young Pope|2016|series|Drama
Planet Earth|2006|series|Documentary
Planet Earth II|2016|series|Documentary
Life|2009|series|Documentary
The Blue Planet|2001|series|Documentary
Blue Planet II|2017|series|Documentary
Oceans|2009|movie|Documentary
March of the Penguins|2005|movie|Documentary,Family
An Inconvenient Truth|2006|movie|Documentary
The Cove|2009|movie|Documentary,Crime
Blackfish|2013|movie|Documentary
Free Solo|2018|movie|Documentary,Adventure,Sports
My Octopus Teacher|2020|movie|Documentary
The Last Dance|2020|series|Documentary,Sports
Formula 1: Drive to Survive|2019|series|Documentary,Sports
Chef's Table|2015|series|Documentary
""".strip().splitlines()
