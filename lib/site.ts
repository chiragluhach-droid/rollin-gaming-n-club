/** Everything about the business that may change. The rest of the site reads it from here. */
export const site = {
  name: "Rollin",
  full: "Rollin Gaming & Party",
  url: "https://rollin.example", // the real address goes here
  area: "Metro Vancouver",
  bar: "Set-up, host and pack-down included.",
  description: "A pop-up games room with golf, cricket, hockey and soccer on a big screen, that turns into a party with lights and music at night. We bring it to you, set it up and take it away.",
  /** Keeps Google away until the prices and contact details below are real. Set to true when the site opens. */
  live: false,
  /** Fill in one of these and the booking form starts sending. WhatsApp: country code and number, digits only. */
  contact: { whatsapp: "", email: "" },
};

/**
 * The two hero films, tall, 1080 by 1920. Each has three files in public/video: name-av1.mp4, name-hevc.mp4 and name.mp4.
 * Their first pictures are public/photos/day.jpg and night.jpg, shown until the film plays.
 */
export const films = { day: "day-1", night: "night-1" };

export type Game = { slug: "golf" | "cricket" | "hockey" | "soccer" | "club"; name: string; line: string; alt: string };

export const games: Game[] = [
  { slug: "golf", name: "Golf", line: "Closest to the pin or longest drive. One swing each, so nobody waits long.", alt: "A golf ball on a tee inside the room, facing a fairway on the big screen" },
  { slug: "cricket", name: "Cricket", line: "Swing hard and clear the rope. Most sixes wins.", alt: "A cricket bat and ball inside the room, facing a floodlit stadium on the big screen" },
  { slug: "hockey", name: "Hockey", line: "A shootout with five pucks and one net.", alt: "A hockey stick and puck inside the room, facing a goal on the big screen" },
  { slug: "soccer", name: "Soccer", line: "Penalties, best of five. Easy for kids, tense for adults.", alt: "A football inside the room, facing a goal on the big screen" },
  { slug: "club", name: "Club", line: "Balls away, lights on. Music, karaoke and room to dance.", alt: "The room as a club, with pink and blue lights, a mirror ball and a microphone" },
];

export type Pack = { slug: string; name: string; price: number; hours: number; line: string; has: string[] };

export const packs: Pack[] = [
  { slug: "play", name: "Play", price: 699, hours: 3, line: "Birthdays and backyards", has: ["All four ball games", "A host to run them", "Live scoreboard"] },
  { slug: "party", name: "Party", price: 1099, hours: 4, line: "Games first, club after", has: ["Everything in Play", "Lights, sound and karaoke", "Clips of your best shots"] },
  { slug: "company", name: "Company", price: 1499, hours: 4, line: "Teams, clients and staff parties", has: ["Everything in Party", "Your logo on the screen", "A tournament with prizes"] },
];

export const occasions = ["Birthday", "Wedding or sangeet", "Company party", "Brewery or venue night", "School or club event", "Something else"];

export const questions = [
  { q: "What do you need from us?", a: "Flat ground, power nearby and a photo of the space. We tell you if it fits before you book." },
  { q: "What if it rains?", a: "We agree a backup with you before the day, such as a covered area or an indoor space." },
  { q: "Is it fun if I have never played?", a: "Yes. The host shows everyone how, and turns are short and easy to try." },
  { q: "Can we play and dance at the same time?", a: "No. We put the balls, bats and clubs away first, then the lights and music start." },
  { q: "Do you bring drinks?", a: "No. You or your venue look after food and drinks." },
  { q: "Where do you go?", a: `All over ${site.area}. If you are further out, ask us and we will tell you if we can make it.` },
];

export const money = (n: number) => `$${n.toLocaleString("en-CA")}`;
