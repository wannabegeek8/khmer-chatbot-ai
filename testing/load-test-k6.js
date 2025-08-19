// Load Testing Script for Khmer Chatbot AI using k6
import http from 'k6/http';
import { check, sleep } from 'k6';
import { Rate } from 'k6/metrics';

// Custom metrics
const errorRate = new Rate('errors');

export let options = {
  stages: [
    { duration: '2m', target: 10 }, // Ramp up to 10 users
    { duration: '5m', target: 50 }, // Stay at 50 users
    { duration: '2m', target: 100 }, // Ramp up to 100 users
    { duration: '5m', target: 100 }, // Stay at 100 users
    { duration: '2m', target: 0 },   // Ramp down to 0 users
  ],
  thresholds: {
    http_req_duration: ['p(95)<2000'], // 95% of requests under 2s
    errors: ['rate<0.1'],              // Error rate under 10%
  },
};

const BASE_URL = __ENV.BASE_URL || 'http://localhost:8000';
const API_KEY = __ENV.API_KEY || 'test-api-key';

// Test data
const conversationPayloads = [
  { message: 'សួស្តី', tier: 'free' },
  { message: 'Hello, how are you?', tier: 'pro' },
  { message: 'តើអ្នកអាចជួយខ្ញុំបានទេ?', tier: 'enterprise' },
];

export default function () {
  const payload = conversationPayloads[Math.floor(Math.random() * conversationPayloads.length)];
  
  // Test chat endpoint
  const chatResponse = http.post(`${BASE_URL}/api/chat`, JSON.stringify({
    message: payload.message,
    tier: payload.tier,
    user_id: `test_user_${__VU}`,
  }), {
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${API_KEY}`,
    },
  });

  check(chatResponse, {
    'chat status is 200': (r) => r.status === 200,
    'chat response time < 2s': (r) => r.timings.duration < 2000,
    'chat response has message': (r) => JSON.parse(r.body).response !== undefined,
  });

  errorRate.add(chatResponse.status !== 200);

  // Test WebSocket connection simulation
  const wsResponse = http.get(`${BASE_URL}/api/ws-test`, {
    headers: { 'Authorization': `Bearer ${API_KEY}` },
  });

  check(wsResponse, {
    'websocket status is 200': (r) => r.status === 200,
    'websocket connection successful': (r) => r.body.includes('connected'),
  });

  // Test tier-based rate limiting
  const rateLimitResponse = http.post(`${BASE_URL}/api/chat`, JSON.stringify({
    message: 'rate limit test',
    tier: 'free',
  }), {
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${API_KEY}`,
    },
  });

  check(rateLimitResponse, {
    'rate limit not exceeded': (r) => r.status !== 429,
  });

  sleep(1);
}

// Stress test scenario
export function stressTest() {
  const stressPayload = {
    message: 'stress test message ' + Date.now(),
    tier: 'enterprise',
    concurrent: true,
  };

  const responses = http.batch([
    ['POST', `${BASE_URL}/api/chat`, JSON.stringify(stressPayload), {
      headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${API_KEY}` }
    }],
    ['GET', `${BASE_URL}/api/health`, null, {
      headers: { 'Authorization': `Bearer ${API_KEY}` }
    }],
    ['POST', `${BASE_URL}/api/chat`, JSON.stringify(stressPayload), {
      headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${API_KEY}` }
    }],
  ]);

  responses.forEach(response => {
    check(response, {
      'stress test response ok': (r) => r.status === 200,
    });
  });
}

// Spike test scenario
export function spikeTest() {
  const spikePayload = {
    message: 'spike test message',
    tier: 'pro',
  };

  const response = http.post(`${BASE_URL}/api/chat`, JSON.stringify(spikePayload), {
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${API_KEY}`,
    },
  });

  check(response, {
    'spike test handled': (r) => r.status === 200 || r.status === 429,
  });
}
