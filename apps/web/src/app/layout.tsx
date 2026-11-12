import type { Metadata } from "next";
import "../styles/globals.css";

export const metadata: Metadata = {
  title: "လှလှလေး (Hla Hla Lay) — မြန်မာ့ထိပ်တန်း မိတ်ကပ်ပညာရှင်များ စုစည်းရာ",
  description:
    "မြန်မာနိုင်ငံရှိ သတို့သမီး၊ မင်္ဂလာဆောင်၊ ညစာစားပွဲနှင့် အခမ်းအနားများအတွက် ကျွမ်းကျင်မိတ်ကပ်ပညာရှင်များကို ရှာဖွေပြီး တိုက်ရိုက်ရက်ချိန်းတောင်းဆိုနိုင်သော အလှအပ ပလက်ဖောင်း။",
  keywords: [
    "မိတ်ကပ်",
    "သတို့သမီး မိတ်ကပ်",
    "မြန်မာမိတ်ကပ်",
    "Hla Hla Lay",
    "Makeup Artist Myanmar",
    "Bridal Makeup Yangon",
    "Mandalay Makeup",
  ],
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="my" className="scroll-smooth">
      <body className="bg-ivory-100 text-charcoal-900 antialiased min-h-screen flex flex-col font-burmese">
        {children}
      </body>
    </html>
  );
}
