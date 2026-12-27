import { profile } from "@/data/profile";
import { serializeJsonLd } from "@/lib/serialization";
import { stations, yearsOfExperience } from "@/lib/transit";
import type { Metadata } from "next";
import { Overpass } from "next/font/google";
import "./globals.css";

const siteUrl = "https://yashwanth-vandanapu.dev";

const overpass = Overpass({ subsets: ["latin"], variable: "--font-overpass", display: "swap" });

// Computed at build time; the daily scheduled rebuild keeps the years current.
export function generateMetadata(): Metadata {
  const title = `${profile.name} | ${profile.headline}`;
  const description = `Full-stack engineer in Canada with ${yearsOfExperience()}+ years building accessible web apps, Node.js APIs and AI developer tools, including SurveyMonkey’s Wrench MCP server.`;
  return {
    metadataBase: new URL(siteUrl),
    title: { default: title, template: `%s | ${profile.name}` },
    description,
    keywords: [profile.name, "Senior Software Engineer", "Full-stack development", ...specialties],
    authors: [{ name: profile.name, url: siteUrl }],
    creator: profile.name,
    publisher: profile.name,
    robots: {
      index: true,
      follow: true,
      googleBot: {
        index: true,
        follow: true,
        "max-video-preview": -1,
        "max-image-preview": "large",
        "max-snippet": -1,
      },
    },
    openGraph: {
      type: "website",
      locale: "en_CA",
      url: siteUrl,
      siteName: profile.name,
      title,
      description,
      images: [{ url: "/opengraph-image", width: 1200, height: 630, alt: title }],
    },
    twitter: {
      card: "summary_large_image",
      title,
      description,
      images: ["/opengraph-image"],
      creator: "@yashwanth_v",
    },
    alternates: {
      canonical: siteUrl,
      types: { "application/rss+xml": "/feed.xml" },
    },
    category: "technology",
  };
}

const currentRole = stations.find(station => station.current);
const specialties = [
  "React", "Vue", "Angular", "Next.js", "TypeScript", "JavaScript", "NestJS", "Node.js",
  "Design systems", "Web accessibility", "Playwright", "AI agent workflows",
  "Model Context Protocol (MCP)", "Figma MCP", "Splunk RUM",
];

// JSON-LD Structured Data
const jsonLd = {
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Person",
      "@id": `${siteUrl}/#person`,
      name: profile.name,
      url: siteUrl,
      image: `${siteUrl}/opengraph-image`,
      jobTitle: currentRole?.role ?? "Senior Software Engineer",
      worksFor: currentRole && {
        "@type": "Organization",
        name: currentRole.company,
      },
      alumniOf: { "@type": "CollegeOrUniversity", name: "UPES" },
      knowsAbout: specialties,
      sameAs: [
        profile.linkedin,
        "https://github.com/yashwanth1796",
      ],
    },
    {
      "@type": "WebSite",
      "@id": `${siteUrl}/#website`,
      url: siteUrl,
      name: profile.name,
      description: "Personal portfolio and blog of Yashwanth Kumar Vandanapu, Senior Software Engineer",
      publisher: {
        "@id": `${siteUrl}/#person`,
      },
    },
    {
      "@type": "ProfilePage",
      "@id": `${siteUrl}/#profilepage`,
      url: siteUrl,
      name: "Yashwanth Kumar Vandanapu - Portfolio",
      mainEntity: {
        "@id": `${siteUrl}/#person`,
      },
    },
  ],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={overpass.variable} suppressHydrationWarning>
      <head>
        <link rel="icon" href="/favicon.ico" sizes="any" />
        <link rel="icon" href="/icon.svg" type="image/svg+xml" />
        <link rel="apple-touch-icon" href="/apple-touch-icon.png" />
        <link rel="manifest" href="/manifest.json" />
        <meta name="theme-color" content="#f4f4f1" />
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: serializeJsonLd(jsonLd) }}
        />
      </head>
      <body className="antialiased">
        <a href="#main-content" className="skip-link">Skip to content</a>
        {children}
      </body>
    </html>
  );
}
