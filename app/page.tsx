import Book from "@/components/Book";
import Games from "@/components/Games";
import Hero from "@/components/Hero";
import Inside from "@/components/Inside";
import Occasions from "@/components/Occasions";
import Packs from "@/components/Packs";
import Questions from "@/components/Questions";
import Steps from "@/components/Steps";

export default function Home() {
  return (
    <>
      <Hero />
      <Games />
      <Inside />
      <Occasions />
      <Steps />
      <Packs />
      <Book />
      <Questions />
    </>
  );
}
