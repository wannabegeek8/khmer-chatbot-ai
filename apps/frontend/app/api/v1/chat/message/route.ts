import { NextRequest, NextResponse } from 'next/server'

const BACKEND_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8003'

export async function POST(request: NextRequest) {
  try {
    const body = await request.json()
    
    console.log('Frontend API route received:', {
      message: body.message,
      provider: body.provider,
      language: body.language
    })
    
    const backendResponse = await fetch(`${BACKEND_URL}/api/v1/chat/message`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
    })

    if (!backendResponse.ok) {
      const errorText = await backendResponse.text()
      console.error('Backend API error:', backendResponse.status, errorText)
      throw new Error(`Backend API error: ${backendResponse.status} - ${errorText}`)
    }

    const data = await backendResponse.json()
    console.log('Backend response received:', {
      id: data.id,
      provider: data.provider,
      model: data.model,
      contentLength: data.content?.length
    })
    
    return NextResponse.json(data)
  } catch (error) {
    console.error('API route error:', error)
    return NextResponse.json(
      { error: 'Internal server error', details: error instanceof Error ? error.message : 'Unknown error' },
      { status: 500 }
    )
  }
}