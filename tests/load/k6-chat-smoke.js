/**
 * K6 Load Test: Chat Endpoint Smoke Test
 * 
 * This test performs a 30-second ramp-up to 20 RPS on /v1/chat endpoint
 * using a dummy provider for load testing purposes.
 * 
 * Usage:
 * k6 run tests/load/k6-chat-smoke.js
 * k6 run --vus=10 --duration=5m tests/load/k6-chat-smoke.js
 */

import http from 'k6/http';
import { check, sleep } from 'k6';
import { Rate, Counter } from 'k6/metrics';

// Test configuration
const BASE_URL = __ENV.BASE_URL || 'http://localhost:8000';
const AUTH_TOKEN = __ENV.AUTH_TOKEN || 'test-token';
const RAMP_UP_DURATION = __ENV.RAMP_UP_DURATION || '30s';
const TARGET_RPS = parseInt(__ENV.TARGET_RPS) || 20;

// Custom metrics
const successRate = new Rate('success_rate');
const chatRequests = new Counter('chat_requests');
const khmerLanguageRequests = new Counter('khmer_language_requests');

// Test options
export const options = {
  stages: [
    { duration: RAMP_UP_DURATION, target: TARGET_RPS }, // Ramp up to 20 RPS
    { duration: '2m', target: TARGET_RPS }, // Stay at 20 RPS
    { duration: '30s', target: 0 }, // Ramp down
  ],
  thresholds: {
    http_req_duration: ['p(95)<2000'], // 95% of requests under 2s
    http_req_failed: ['rate<0.1'], // Error rate under 10%
    success_rate: ['rate>0.95'], // Success rate above 95%
  },
};

// Test data - Khmer and English messages
const testMessages = [
  {
    messages: [{ role: 'user', content: 'សួស្តី! អ្នកសុខសប្បាយទេ?' }], // Hello! How are you?
    language: 'khmer',
  },
  {
    messages: [{ role: 'user', content: 'តើអ្នកអាចជួយខ្ញុំយ៉ាងណាដែរ?' }], // How can you help me?
    language: 'khmer',
  },
  {
    messages: [{ role: 'user', content: 'Hello, how are you?' }],
    language: 'english',
  },
  {
    messages: [{ role: 'user', content: 'What can you do?' }],
    language: 'english',
  },
  {
    messages: [{ role: 'user', content: 'ប្រាប់ខ្ញុំអំពីអាកាសធាតុ' }], // Tell me about the weather
    language: 'khmer',
  },
];

// Helper function to generate dummy response
function generateDummyResponse(messages) {
  const lastMessage = messages[messages.length - 1].content;
  
  // Simple response generation based on message content
  let response;
  if (lastMessage.includes('សួស្តី') || lastMessage.includes('hello')) {
    response = 'សួស្តី! ខ្ញុំអាចជួយអ្នកយ៉ាងណាដែរ?'; // Hello! How can I help you?
  } else if (lastMessage.includes('អាកាសធាតុ') || lastMessage.includes('weather')) {
    response = 'អាកាសធាតុថ្ងៃនេះល្អប្រសើរ។'; // The weather is nice today.
  } else {
    response = 'ខ្ញុំយល់ហើយ ខ្ញុំនឹងជួយអ្នក។'; // I understand, I'll help you.
  }

  return {
    id: `chatcmpl-${Date.now()}`,
    object: 'chat.completion',
    created: Math.floor(Date.now() / 1000),
    model: 'gpt-3.5-turbo',
    choices: [{
      index: 0,
      message: {
        role: 'assistant',
        content: response,
      },
      finish_reason: 'stop',
    }],
    usage: {
      prompt_tokens: 10,
      completion_tokens: response.length,
      total_tokens: 10 + response.length,
    },
  };
}

// Main test function
export default function () {
  const testData = testMessages[Math.floor(Math.random() * testMessages.length)];
  
  // Prepare request payload
  const payload = {
    messages: testData.messages,
    model: 'gpt-3.5-turbo',
    max_tokens: 150,
    temperature: 0.7,
  };

  // Set headers
  const headers = {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${AUTH_TOKEN}`,
  };

  // Make request
  const response = http.post(
    `${BASE_URL}/v1/chat/completions`,
    JSON.stringify(payload),
    { headers }
  );

  // Track metrics
  chatRequests.add(1);
  if (testData.language === 'khmer') {
    khmerLanguageRequests.add(1);
  }

  // Validate response
  const success = check(response, {
    'status is 200': (r) => r.status === 200,
    'response time < 2s': (r) => r.timings.duration < 2000,
    'has choices': (r) => JSON.parse(r.body).choices && JSON.parse(r.body).choices.length > 0,
    'has content': (r) => JSON.parse(r.body).choices[0].message.content,
    'has usage': (r) => JSON.parse(r.body).usage,
  });

  successRate.add(success);

  // Log response details for debugging
  if (__ENV.DEBUG) {
    console.log(`Response time: ${response.timings.duration}ms`);
    console.log(`Response body: ${response.body}`);
  }

  // Simulate realistic think time between requests
  sleep(Math.random() * 2 + 1); // 1-3 seconds between requests
}

// Setup function - runs once per VU
export function setup() {
  console.log(`Starting load test against ${BASE_URL}`);
  console.log(`Target RPS: ${TARGET_RPS}`);
  console.log(`Ramp up duration: ${RAMP_UP_DURATION}`);
  
  // Test connection
  const healthCheck = http.get(`${BASE_URL}/health`);
  if (healthCheck.status !== 200) {
    console.error('Health check failed - aborting test');
    return { abort: true };
  }
  
  return { targetUrl: BASE_URL, authToken: AUTH_TOKEN };
}

// Teardown function - runs once after all VUs
export function teardown(data) {
  console.log('Load test completed');
  console.log(`Total chat requests: ${chatRequests}`);
  console.log(`Khmer language requests: ${khmerLanguageRequests}`);
}

// Export configuration for different test scenarios
export const smokeTest = {
  vus: 1,
  duration: '30s',
  thresholds: {
    http_req_duration: ['p(95)<1000'],
    http_req_failed: ['rate<0.05'],
  },
};

export const loadTest = {
  stages: [
    { duration: '2m', target: 10 }, // Ramp up
    { duration: '5m', target: 10 }, // Stay at 10 VUs
    { duration: '2m', target: 0 }, // Ramp down
  ],
  thresholds: {
    http_req_duration: ['p(95)<2000'],
    http_req_failed: ['rate<0.1'],
  },
};

export const stressTest = {
  stages: [
    { duration: '5m', target: 50 }, // Ramp up to 50 VUs
    { duration: '10m', target: 50 }, // Stay at 50 VUs
    { duration: '5m', target: 0 }, // Ramp down
  ],
  thresholds: {
    http_req_duration: ['p(95)<5000'],
    http_req_failed: ['rate<0.2'],
  },
};
