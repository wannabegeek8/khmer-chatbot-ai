import type { Metadata } from 'next'
import { Inter, Noto_Sans_Khmer } from 'next/font/google'
import './globals.css'

const inter = Inter({ subsets: ['latin'] })
const khmer = Noto_Sans_Khmer({ subsets: ['khmer'], weight: ['400','500','700'] })

export const metadata: Metadata = {
  title: 'Khmer AI Chatbot',
  description: 'AI-powered chatbot for Khmer and English speakers',
  keywords: ['Khmer', 'AI', 'chatbot', 'Cambodia', 'artificial intelligence'],
  authors: [{ name: 'Khmer AI Team' }],
  viewport: 'width=device-width, initial-scale=1',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="km">
      <body className={`${khmer.className} ${inter.className}`}>
        {children}
      </body>
    </html>
  )
}
