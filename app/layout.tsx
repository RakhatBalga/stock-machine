import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

const geistSans = Geist({ variable: "--font-geist-sans", subsets: ["latin"] });
const geistMono = Geist_Mono({ variable: "--font-geist-mono", subsets: ["latin"] });

export const metadata: Metadata = {
  metadataBase: new URL(process.env.NEXT_PUBLIC_SITE_URL || "http://localhost:3000"),
  title: "FinScope — Investment Analytics",
  description: "SEC insider activity, financial reports, market news and portfolio analytics.",
  icons: { icon: "/favicon.svg", shortcut: "/favicon.svg" },
  openGraph: { title:"FinScope", description:"SEC filings, market news and portfolio intelligence.", images:[{url:"/og.png",width:1731,height:909,alt:"FinScope financial intelligence dashboard"}] },
  twitter: { card:"summary_large_image", title:"FinScope", description:"Investment analytics with source-linked data.", images:["/og.png"] },
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body className={`${geistSans.variable} ${geistMono.variable}`}>{children}</body></html>;
}
