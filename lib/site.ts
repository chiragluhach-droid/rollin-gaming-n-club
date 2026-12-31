/** Everything about the business that may change. The rest of the site reads it from here. */
export const site = {
  name: "Rollin",
  full: "Rollin Gaming & Party",
  url: "https://rollin-gilt.vercel.app", // change it when there is a domain
  area: "Metro Vancouver",
  /** The lines that drift past at the very top. */
  bar: ["Games by day, club by night", "Golf, cricket, hockey and soccer", "Set-up, host and pack-down included"],
  description: "A pop-up games room with golf, cricket, hockey and soccer on a big screen, that turns into a party with lights and music at night. We bring it to you, set it up and take it away.",
  /** Keeps Google away until the prices and contact details below are real. Set to true when the site opens. */
  live: false,
  /** Fill in one of these and the booking form starts sending. WhatsApp: country code and number, digits only. */
  contact: { whatsapp: "", email: "" },
};

/** The hero film: day turns to night and back, tall, 1080 by 1920. Its first picture is public/photos/hero.jpg. See README. */
export const film = "hero-2";

export type Game = { slug: "golf" | "cricket" | "hockey" | "soccer" | "club"; name: string; line: string; alt: string };

export const games: Game[] = [
  { slug: "golf", name: "Golf", line: "Closest to the pin or longest drive. One swing each, so nobody waits long.", alt: "A man at the top of his swing on a turf mat, facing a sunny fairway on the big screen" },
  { slug: "club", name: "Club", line: "Balls away, lights on. Music, karaoke and room to dance.", alt: "Friends dancing under a mirror ball in the lit-up Rollin room at night, with a DJ at the side" },
  { slug: "cricket", name: "Cricket", line: "Swing hard and clear the rope. Most sixes wins.", alt: "A man hitting a cricket ball high towards a floodlit stadium on the big screen" },
  { slug: "hockey", name: "Hockey", line: "A shootout with five pucks and one net.", alt: "A man shooting a puck at an open net on the big screen" },
  { slug: "soccer", name: "Soccer", line: "Penalties, best of five. Easy for kids, tense for adults.", alt: "A man about to strike a football at the goal on the big screen" },
];

export type Pack = { slug: string; name: string; price: number; hours: number; line: string };

export const packs: Pack[] = [
  { slug: "play", name: "Play", price: 699, hours: 3, line: "Birthdays and backyards" },
  { slug: "party", name: "Party", price: 1099, hours: 4, line: "Games first, club after" },
  { slug: "company", name: "Company", price: 1499, hours: 4, line: "Teams, clients and staff parties" },
];

/** What a package can include. `from` is the first package that has it (0 is Play); the ones after it have it too. */
export const included = [
  { name: "All four ball games", from: 0 },
  { name: "A host to run them", from: 0 },
  { name: "Live scoreboard", from: 0 },
  { name: "Lights, sound and karaoke", from: 1 },
  { name: "Clips of your best shots", from: 1 },
  { name: "Your logo on the screen", from: 2 },
  { name: "A tournament with prizes", from: 2 },
];

export const occasions = ["Birthday", "Wedding or sangeet", "Company party", "Brewery or venue night", "School or club event", "Something else"];

/** The cards of "What's the occasion?". `occasion` is one of the names above. */
export const parties = [
  { occasion: "Brewery or venue night", name: "Brewery and venue nights", line: "People walk up, take a swing and stay for another round.", button: "Plan a venue night", photo: "occasion-venue", alt: "A man taking a hockey shot at the big screen on a brewery patio at night, with people cheering at the tables" },
  { occasion: "Birthday", name: "Birthdays", line: "Games first, then a dance floor. You bring the cake.", button: "Plan a birthday", photo: "occasion-birthday", alt: "A girl kicking a football at the big screen while her family cheers, with a birthday cake on the table" },
  { occasion: "Wedding or sangeet", name: "Weddings and sangeets", line: "Something to play while the photos are taken, and a floor for after dinner.", button: "Plan a wedding", photo: "occasion-wedding", alt: "A bride-to-be and groom dancing with family and friends under marigold garlands and a mirror ball" },
  { occasion: "Company party", name: "Company parties", line: "Your logo on the screen, a small tournament, and nobody needs to be good at golf.", button: "Plan a company party", photo: "occasion-company", alt: "A woman finishing a golf swing while five colleagues clap" },
];

/** The dots of "Look inside". `from` is the picture (0 to 34, 17 is the front) that shows the thing best. */
export const inside = {
  games: [
    { slug: "screen", name: "Screen", line: "Golf, cricket, hockey and soccer, all on one big screen.", from: 17 },
    { slug: "turf", name: "Turf", line: "This is where you tee off, bat and shoot.", from: 12 },
    { slug: "scores", name: "Scoreboard", line: "Your shot goes up as soon as you take it.", from: 7 },
    { slug: "speakers", name: "Speakers", line: "Music while you play, and louder when the lights drop.", from: 6 },
  ],
  club: [
    { slug: "ball", name: "Mirror ball", line: "It throws light over every wall when the music starts.", from: 20 },
    { slug: "mic", name: "Microphone", line: "Karaoke, for anyone brave enough.", from: 21 },
    { slug: "screen", name: "Screen", line: "The scores make way for a light show.", from: 9 },
    { slug: "speakers", name: "Speakers", line: "They come with the room, so there is nothing else to rent.", from: 6 },
  ],
};

export const questions = [
  { q: "What do you need from us?", a: "Flat ground, power nearby and a photo of the space. We tell you if it fits before you book." },
  { q: "What if it rains?", a: "We agree a backup with you before the day, such as a covered area or an indoor space." },
  { q: "Is it fun if I have never played?", a: "Yes. The host shows everyone how, and turns are short and easy to try." },
  { q: "Where do you go?", a: `All over ${site.area}. If you are further out, ask us and we will tell you if we can make it.` },
];

export const money = (n: number) => `$${n.toLocaleString("en-CA")}`;
