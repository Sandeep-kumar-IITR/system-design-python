# News Feed System

Build a feed that shows posts from accounts a user follows, ordered by time or a simple ranking score.

## 1. Two ways to build a feed

- **Fan-out on write:** when someone posts, copy the post ID into followers' feed lists. Reads are fast; writes become expensive for users with many followers.
- **Fan-out on read:** when a user opens the feed, fetch recent posts from followed accounts and merge them. Writes are cheap; reads are more expensive.

Start with fan-out on read because it is easier to understand and implement.

## 2. Requirements

Create posts, follow/unfollow users, fetch a paginated feed, and hide deleted/private posts. Use cursor pagination rather than offset pagination for a changing feed.

## 3. Class diagram

```mermaid
classDiagram
    class FeedService {
      +create_post(author, body)
      +follow(user, target)
      +get_feed(user, cursor, limit)
    }
    class UserRepository
    class PostRepository {
      +recent_posts(author_ids, cursor, limit)
    }
    class FollowRepository {
      +following(user_id) list
    }
    class FeedRanker {
      +rank(posts) list
    }
    class FeedCursor {
      +created_at
      +post_id
    }
    FeedService --> UserRepository
    FeedService --> PostRepository
    FeedService --> FollowRepository
    FeedService --> FeedRanker
    FeedService ..> FeedCursor
```

## 4. Feed read flow

```mermaid
flowchart TD
    A[User requests feed] --> B[Load followed user IDs]
    B --> C[Fetch recent posts for those authors]
    C --> D[Filter deleted/private/ineligible posts]
    D --> E[Merge and sort or rank]
    E --> F[Apply cursor and page limit]
    F --> G[Return posts and next cursor]
```

## 5. Suggested interface

```python
class FeedService:
    def create_post(self, author_id: str, text: str): ...
    def follow(self, user_id: str, target_id: str) -> None: ...
    def get_feed(self, user_id: str, cursor=None, limit=20): ...
```

Use a stable ordering such as `(created_at, post_id)` so posts with the same timestamp are not skipped.

## 6. Implementation steps

1. Define User, Post, and Follow records.
2. Implement post creation and follow/unfollow.
3. Fetch recent posts from followed authors.
4. Merge results and sort newest first.
5. Add cursor pagination.
6. Enforce privacy and block rules before returning content.
7. Compare fan-out-on-write for high-follower accounts.

## 7. Tests

- User sees posts from followed accounts, not unrelated users.
- Unfollowed account posts disappear.
- Deleted/private posts are filtered.
- Equal timestamps do not cause duplicates or skipped pages.
- Empty feed returns an empty list and no cursor.
- Pagination remains stable when new posts arrive.

## 8. Run and extend

Install requirements and run `pytest` at the repository root.

**Extensions:** ranking features, feed cache, fan-out workers, celebrity-user hybrid strategy, read receipts, moderation, and recommendation candidates.

## 9. Trade-offs

Fan-out-on-write improves reads but can create huge write amplification. Fan-out-on-read shifts work to feed requests. Real systems often combine both strategies and use caches; ranking should be explainable and respect privacy.
