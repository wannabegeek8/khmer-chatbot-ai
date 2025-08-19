import { test, expect } from '@playwright/test';

/**
 * End-to-end tests for chat functionality
 * Tests cover:
 * - /chat page renders correctly
 * - Language toggle works between Khmer and English
 * - Chat interface functionality
 * - Responsive design
 */

test.describe('Chat Page E2E Tests', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/chat');
  });

  test('should render chat page correctly', async ({ page }) => {
    // Check page title
    await expect(page).toHaveTitle(/Chat | Khmer AI Chatbot/);
    
    // Check chat interface is visible
    await expect(page.locator('[data-testid="chat-container"]')).toBeVisible();
    
    // Check message input is present
    await expect(page.locator('[data-testid="message-input"]')).toBeVisible();
    
    // Check send button is present
    await expect(page.locator('[data-testid="send-button"]')).toBeVisible();
    
    // Check language toggle is present
    await expect(page.locator('[data-testid="language-toggle"]')).toBeVisible();
  });

  test('should toggle language between Khmer and English', async ({ page }) => {
    const languageToggle = page.locator('[data-testid="language-toggle"]');
    const sendButton = page.locator('[data-testid="send-button"]');
    
    // Initially should be in English
    await expect(sendButton).toHaveText(/Send/);
    
    // Toggle to Khmer
    await languageToggle.click();
    
    // Should now be in Khmer
    await expect(sendButton).toHaveText(/ផ្ញើ/); // Send in Khmer
    
    // Toggle back to English
    await languageToggle.click();
    
    // Should be back to English
    await expect(sendButton).toHaveText(/Send/);
  });

  test('should display welcome message in correct language', async ({ page }) => {
    const welcomeMessage = page.locator('[data-testid="welcome-message"]');
    
    // Check English welcome message
    await expect(welcomeMessage).toContainText(/Welcome to Khmer AI Chatbot/);
    
    // Toggle to Khmer
    await page.locator('[data-testid="language-toggle"]').click();
    
    // Check Khmer welcome message
    await expect(welcomeMessage).toContainText(/សួស្តី! ស្វាគមន៍មកកាន់ប្រព័ន្ធជំនួយ AI ខ្មែរ/); // Welcome to Khmer AI Chatbot
  });

  test('should handle chat message submission', async ({ page }) => {
    const messageInput = page.locator('[data-testid="message-input"]');
    const sendButton = page.locator('[data-testid="send-button"]');
    
    // Type a message
    await messageInput.fill('Hello, how are you?');
    
    // Submit message
    await sendButton.click();
    
    // Check message appears in chat
    await expect(page.locator('[data-testid="user-message"]')).toContainText('Hello, how are you?');
    
    // Check bot response appears (mocked response)
    await expect(page.locator('[data-testid="bot-message"]')).toBeVisible();
  });

  test('should handle Khmer language chat messages', async ({ page }) => {
    const messageInput = page.locator('[data-testid="message-input"]');
    const sendButton = page.locator('[data-testid="send-button"]');
    
    // Toggle to Khmer
    await page.locator('[data-testid="language-toggle"]').click();
    
    // Type Khmer message
    await messageInput.fill('សួស្តី! អ្នកសុខសប្បាយទេ?'); // Hello! How are you?
    
    // Submit message
    await sendButton.click();
    
    // Check Khmer message appears
    await expect(page.locator('[data-testid="user-message"]')).toContainText('សួស្តី! អ្នកសុខសប្បាយទេ?');
  });

  test('should display typing indicator', async ({ page }) => {
    const messageInput = page.locator('[data-testid="message-input"]');
    const sendButton = page.locator('[data-testid="send-button"]');
    
    await messageInput.fill('Test message');
    await sendButton.click();
    
    // Check typing indicator appears
    await expect(page.locator('[data-testid="typing-indicator"]')).toBeVisible();
    
    // Should disappear after response
    await expect(page.locator('[data-testid="typing-indicator"]')).toBeHidden();
  });

  test('should handle empty message submission', async ({ page }) => {
    const sendButton = page.locator('[data-testid="send-button"]');
    
    // Try to send empty message
    await sendButton.click();
    
    // Should show validation error
    await expect(page.locator('[data-testid="validation-error"]')).toBeVisible();
  });

  test('should be responsive on mobile', async ({ page }) => {
    // Set mobile viewport
    await page.setViewportSize({ width: 375, height: 667 });
    
    // Check chat interface is still usable
    await expect(page.locator('[data-testid="chat-container"]')).toBeVisible();
    
    // Check input field is accessible
    await expect(page.locator('[data-testid="message-input"]')).toBeVisible();
    
    // Check language toggle is still present
    await expect(page.locator('[data-testid="language-toggle"]')).toBeVisible();
  });

  test('should display error states appropriately', async ({ page }) => {
    // Mock network error
    await page.route('**/api/chat', route => route.abort('network-error'));
    
    const messageInput = page.locator('[data-testid="message-input"]');
    const sendButton = page.locator('[data-testid="send-button"]');
    
    await messageInput.fill('Test message');
    await sendButton.click();
    
    // Should display error message
    await expect(page.locator('[data-testid="error-message"]')).toBeVisible();
    await expect(page.locator('[data-testid="error-message"]')).toContainText(/Error/);
  });

  test('should clear chat history', async ({ page }) => {
    const messageInput = page.locator('[data-testid="message-input"]');
    const sendButton = page.locator('[data-testid="send-button"]');
    const clearButton = page.locator('[data-testid="clear-chat"]');
    
    // Send a message
    await messageInput.fill('Test message');
    await sendButton.click();
    
    // Verify message is present
    await expect(page.locator('[data-testid="user-message"]')).toBeVisible();
    
    // Clear chat
    await clearButton.click();
    
    // Verify chat is cleared
    await expect(page.locator('[data-testid="user-message"]')).toBeHidden();
  });
});

test.describe('Accessibility Tests', () => {
  test('should be keyboard navigable', async ({ page }) => {
    const messageInput = page.locator('[data-testid="message-input"]');
    const sendButton = page.locator('[data-testid="send-button"]');
    
    // Tab navigation
    await page.keyboard.press('Tab');
    await expect(messageInput).toBeFocused();
    
    await messageInput.fill('Keyboard test');
    await page.keyboard.press('Tab');
    await page.keyboard.press('Enter');
    
    await expect(page.locator('[data-testid="user-message"]')).toContainText('Keyboard test');
  });

  test('should have proper ARIA labels', async ({ page }) => {
    await expect(page.locator('[data-testid="message-input"]')).toHaveAttribute('aria-label', /message/i);
    await expect(page.locator('[data-testid="send-button"]')).toHaveAttribute('aria-label', /send/i);
    await expect(page.locator('[data-testid="language-toggle"]')).toHaveAttribute('aria-label', /language/i);
  });
});
