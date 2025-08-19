# Datadog Monitoring Configuration for Khmer Chatbot AI
terraform {
  required_providers {
    datadog = {
      source  = "datadog/datadog"
      version = ">= 3.0"
    }
  }
}

# Datadog Dashboard for Khmer Chatbot AI
resource "datadog_dashboard" "khmer_chatbot_dashboard" {
  title       = "Khmer Chatbot AI - Production Monitoring"
  description = "Comprehensive monitoring dashboard for Khmer Chatbot AI v6.0"
  layout_type = "ordered"

  widget {
    alert_graph_definition {
      alert_id = datadog_monitor.high_error_rate.id
      viz_type = "timeseries"
      title    = "High Error Rate Alert"
    }
  }

  widget {
    timeseries_definition {
      title = "Request Rate by Tier"
      request {
        q = "avg:khmer_chatbot.request_rate{*} by {tier}"
      }
    }
  }

  widget {
    timeseries_definition {
      title = "Response Time P95"
      request {
        q = "avg:khmer_chatbot.response_time.95percentile{*}"
      }
    }
  }

  widget {
    timeseries_definition {
      title = "Daily Spend by Tier"
      request {
        q = "sum:khmer_chatbot.daily_spend{*} by {tier}"
      }
    }
  }

  widget {
    timeseries_definition {
      title = "Active WebSocket Connections"
      request {
        q = "avg:khmer_chatbot.websocket_connections{*}"
      }
    }
  }

  widget {
    timeseries_definition {
      title = "LLM API Success Rate"
      request {
        q = "avg:khmer_chatbot.llm_success_rate{*}"
      }
    }
  }

  widget {
    query_value_definition {
      title = "Current Daily Spend"
      request {
        q = "sum:khmer_chatbot.daily_spend{*}"
      }
    }
  }

  widget {
    toplist_definition {
      title = "Top Error Sources"
      request {
        q = "top(avg:khmer_chatbot.errors{*} by {source}, 10, 'mean', 'desc')"
      }
    }
  }
}

# High Error Rate Monitor
resource "datadog_monitor" "high_error_rate" {
  name    = "Khmer Chatbot - High Error Rate"
  type    = "metric alert"
  message = "@slack-khmer-chatbot-alerts High error rate detected: {{value}}%"

  query = "avg(last_5m):avg:khmer_chatbot.error_rate{*} > 5"

  monitor_thresholds {
    warning  = 2
    critical = 5
  }

  notify_no_data    = false
  renotify_interval = 10
}

# Daily Spend Monitor
resource "datadog_monitor" "daily_spend_exceeded" {
  name    = "Khmer Chatbot - Daily Spend Exceeded"
  type    = "metric alert"
  message = "@slack-khmer-chatbot-alerts Daily spend limit exceeded: ${{value}}"

  query = "avg(last_1h):sum:khmer_chatbot.daily_spend{*} > 300"

  monitor_thresholds {
    warning  = 240
    critical = 300
  }

  notify_no_data    = false
  renotify_interval = 60
}

# WebSocket Connection Monitor
resource "datadog_monitor" "websocket_disconnects" {
  name    = "Khmer Chatbot - WebSocket Disconnects"
  type    = "metric alert"
  message = "@slack-khmer-chatbot-alerts High WebSocket disconnections: {{value}}"

  query = "avg(last_5m):avg:khmer_chatbot.websocket_disconnects{*} > 10"

  monitor_thresholds {
    warning  = 5
    critical = 10
  }

  notify_no_data    = false
  renotify_interval = 5
}
