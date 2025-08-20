import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'Khmer AI Chatbot',
  description: 'AI-powered chatbot with Khmer language support',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className="antialiased">
        {children}
      </body>
    </html>
  )
}
