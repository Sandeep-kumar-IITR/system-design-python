# Chat System

Build one-to-one and group messaging with message history, ordering, delivery receipts, and reconnect support.

## 1. Basic mental model

A client sends a message to a conversation. The server authenticates the sender, checks membership, assigns a message ID/sequence, persists it, and forwards it to online recipients. Offline users retrieve it later.

## 2. Requirements

- Create conversations and manage members.
- Send and fetch messages.
- Preserve per-conversation ordering.
- Support sent/delivered/read receipts.
- Reconnect and fetch messages after the last seen cursor.
- Prevent duplicate messages on client retries.

First version: synchronous service methods and in-memory repositories. Add WebSockets and a broker later.

## 3. Class diagram

```mermaid
classDiagram
    class ChatService {
      +send_message(command) Message
      +history(conversation_id, cursor, limit)
      +mark_read(user_id, message_id)
    }
    class Conversation
    class Message {
      +id: str
      +conversation_id: str
      +sequence: int
      +sender_id: str
      +body: str
    }
    class MessageRepository {
      +save(message)
      +list_after(conversation, cursor)
    }
    class MembershipRepository {
      +is_member(user, conversation) bool
    }
    class ConnectionManager {
      +send_to_user(user, event)
    }
    ChatService --> MessageRepository
    ChatService --> MembershipRepository
    ChatService --> ConnectionManager
    Conversation o-- Message
```

## 4. Send-message flow

```mermaid
flowchart TD
    A[Client sends message + idempotency key] --> B[Authenticate user]
    B --> C[Check conversation membership]
    C --> D{Authorized?}
    D -- No --> E[Reject]
    D -- Yes --> F[Check duplicate key]
    F --> G{Already stored?}
    G -- Yes --> H[Return existing message]
    G -- No --> I[Assign sequence and persist]
    I --> J[Send event to online recipients]
    J --> K[Return message acknowledgement]
    K --> L[Offline recipient syncs history later]
```

## 5. Suggested interface

```python
class ChatService:
    def send_message(self, sender_id, conversation_id, body, idempotency_key): ...
    def history(self, user_id, conversation_id, before_sequence=None, limit=50): ...
```

Never trust a conversation ID supplied by the client without checking membership.

## 6. Implementation steps

1. Model Conversation, Membership, Message, and Receipt.
2. Add authorization checks.
3. Persist messages before acknowledging success.
4. Assign monotonically increasing sequence numbers per conversation.
5. Add idempotency for retrying clients.
6. Implement history pagination.
7. Add a connection manager and fake online clients.
8. Add WebSocket transport and offline sync as later milestones.

## 7. Tests

- Non-members cannot read or send messages.
- Messages have increasing sequence numbers within a conversation.
- Retrying the same idempotency key does not create duplicates.
- History pagination returns each message once.
- Offline recipients can retrieve missed messages.
- Read receipts cannot refer to another conversation's message.

## 8. Run and extend

Run `pytest` from the root. Keep transport code separate from chat domain logic.

**Extensions:** WebSocket gateways, pub/sub, presence, typing indicators, attachments, end-to-end encryption, message retention, and multi-region routing.

## 9. Trade-offs

Persist-before-publish prevents acknowledging messages that may be lost, but introduces latency. Ordering is easiest per conversation, not globally. Presence is approximate because clients disconnect unexpectedly.
