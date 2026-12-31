import type { Metadata, Viewport } from "next";
import { Onest } from "next/font/google";
import localFont from "next/font/local";
import Bar from "@/components/Bar";
import Footer from "@/components/Footer";
import Header from "@/components/Header";
import { site } from "@/lib/site";
import "./globals.css";

// Both are cut down to the weights and letters the site uses: Archivo 800 at width 88 (7 KB) and Unbounded 700 to 800.
const shout = localFont({ src: "./fonts/archivo-shout.woff2", weight: "800", variable: "--shout", display: "swap" }); // the hero's big line
const display = localFont({ src: "./fonts/unbounded-display.woff2", weight: "700 800", variable: "--display", display: "swap", preload: false });
const text = Onest({ subsets: ["latin"], variable: "--text", display: "swap" });

const title = `${site.full}: games by day, club by night`;

export const metadata: Metadata = {
  metadataBase: new URL(site.url),
  title,
  description: site.description,
  alternates: { canonical: "/" },
  robots: site.live ? undefined : { index: false, follow: false },
  openGraph: { title, description: site.description, url: "/", siteName: site.full, type: "website", locale: "en_CA", images: [{ url: "/share-2.jpg", width: 1200, height: 630, type: "image/jpeg", alt: "Let’s roll. Two friends playing golf in the Rollin room" }] },
  twitter: { card: "summary_large_image" },
};

export const viewport: Viewport = { themeColor: "#000000", colorScheme: "dark" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en-CA" className={`${shout.variable} ${display.variable} ${text.variable}`}>
      <body>
        <a href="#main" className="sr-only z-50 rounded-full bg-white px-5 py-3 font-semibold text-black focus:not-sr-only focus:fixed focus:left-4 focus:top-4">
          Skip to content
        </a>
        <Bar />
        <Header />
        <main id="main">{children}</main>
        <Footer />
      </body>
    </html>
  );
}
