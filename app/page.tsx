import Board from "@/components/Board";
import Book from "@/components/Book";
import Games from "@/components/Games";
import Hero from "@/components/Hero";
import Night from "@/components/Night";
import Packs from "@/components/Packs";
import Questions from "@/components/Questions";
import Steps from "@/components/Steps";

export default function Home() {
  return (
    <>
      <Hero />
      <Games />
      <Board />
      <Night />
      <Steps />
      <Packs />
      <Questions />
      <Book />
    </>
  );
}
