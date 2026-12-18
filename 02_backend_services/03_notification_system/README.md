# Notification System

A notification service accepts a request from an application and delivers it through a channel such as email, SMS, or push notification.

## 1. Basic workflow

An order service asks to notify a user. The notification system checks preferences, renders a template, queues the message, sends it through a provider, and records the delivery result.

## 2. Requirements

- Support multiple channels and templates.
- Respect user opt-in, opt-out, and quiet hours.
- Retry transient provider failures.
- Avoid duplicate sends using an idempotency key.
- Track queued, sent, delivered, and failed states.

First version: in-process queue and fake provider. Later use a durable message broker.

## 3. Class diagram

```mermaid
classDiagram
    class NotificationService {
      +send(request) Notification
    }
    class PreferenceService {
      +can_send(user, channel) bool
    }
    class TemplateRenderer {
      +render(template_id, data) str
    }
    class NotificationQueue {
      +publish(notification)
      +consume()
    }
    class ChannelProvider {
      <<interface>>
      +deliver(message) DeliveryResult
    }
    class EmailProvider
    class SmsProvider
    class PushProvider
    class DeliveryRepository {
      +save_status(notification_id, status)
    }
    NotificationService --> PreferenceService
    NotificationService --> TemplateRenderer
    NotificationService --> NotificationQueue
    NotificationQueue --> ChannelProvider
    ChannelProvider <|.. EmailProvider
    ChannelProvider <|.. SmsProvider
    ChannelProvider <|.. PushProvider
    NotificationService --> DeliveryRepository
```

## 4. Delivery flow

```mermaid
flowchart TD
    A[Receive notification request] --> B[Validate and check idempotency]
    B --> C{Already processed?}
    C -- Yes --> D[Return existing status]
    C -- No --> E[Check user preferences]
    E --> F{Allowed?}
    F -- No --> G[Mark suppressed]
    F -- Yes --> H[Render template]
    H --> I[Queue message]
    I --> J[Worker selects channel provider]
    J --> K[Send]
    K --> L{Provider success?}
    L -- Yes --> M[Record sent/delivered status]
    L -- No --> N{Retryable and attempts remain?}
    N -- Yes --> O[Schedule retry with backoff]
    N -- No --> P[Mark failed / dead letter]
```

## 5. Suggested interface

```python
class NotificationService:
    def send(self, request) -> str: ...

class ChannelProvider(Protocol):
    def deliver(self, recipient: str, body: str) -> DeliveryResult: ...
```

Use a provider interface so business logic does not depend on a specific vendor. Keep secrets out of templates and logs.

## 6. Implementation steps

1. Define a request model with user, channel, template, payload, and idempotency key.
2. Implement preference checks.
3. Render templates with strict variable validation.
4. Add fake email/SMS/push providers.
5. Add queue and worker with explicit state transitions.
6. Add retry count, exponential backoff, and dead-letter handling.
7. Persist delivery state and make duplicate requests idempotent.

## 7. Tests

- Opted-out users are suppressed.
- Missing template variables fail before sending.
- Duplicate idempotency keys do not send twice.
- Provider timeout is retried; permanent errors are not.
- Retry limit moves message to failed/dead-letter state.
- Provider implementation can be swapped without changing service logic.

## 8. Run and extend

Run `pytest` from the repository root. Use fake providers in unit tests; no real messages should be sent by tests.

**Extensions:** Kafka/RabbitMQ, scheduled notifications, provider failover, delivery receipts, localization, and per-user throttling.

## 9. Important trade-offs

A queue decouples request latency from provider latency. Delivery is usually at-least-once, so providers and consumers must handle duplicates. “Sent” does not necessarily mean “delivered” or “read”.
