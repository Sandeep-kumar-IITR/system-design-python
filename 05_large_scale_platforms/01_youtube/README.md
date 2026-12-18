# YouTube-Style Video Platform

Design a video platform that lets creators upload videos and viewers stream processed content.

## 1. Understand the two main journeys

**Upload:** accept a video, store the original, process it into multiple resolutions, save metadata, and publish when ready.

**Playback:** fetch metadata, choose an available rendition, deliver video chunks through a CDN, and record engagement.

For the first implementation, simulate object storage and transcoding. You do not need to build a real video codec pipeline.

## 2. Requirements

- Upload a video and track its processing state.
- Store title, description, owner, visibility, and duration.
- Simulate transcoding into multiple resolutions.
- Publish only after processing succeeds.
- Fetch playback metadata and record views/likes.
- Enforce ownership and visibility permissions.

Quality goals: reliable background processing, low playback-start latency, scalable media delivery, and safe access control.

## 3. Core data model

- **Video:** ID, owner ID, title, description, visibility, status, created time.
- **Rendition:** video ID, resolution, codec, object key, processing status.
- **Upload:** upload ID, owner, object key, received bytes, status.
- **Engagement:** video ID, user ID, event type, timestamp.

Suggested states: `UPLOADING -> PROCESSING -> READY`; processing may transition to `FAILED`.

## 4. Class diagram

```mermaid
classDiagram
    class VideoService {
      +start_upload(owner, metadata)
      +complete_upload(video_id)
      +get_playback_info(video_id, viewer)
      +publish(video_id)
    }
    class UploadManager {
      +accept(file) Upload
    }
    class VideoProcessor {
      +transcode(video_id)
    }
    class ObjectStorage {
      <<interface>>
      +put(object_key, data)
      +get_url(object_key)
    }
    class VideoRepository {
      +save(video)
      +find(video_id)
    }
    class Video {
      +id: str
      +status: VideoStatus
      +owner_id: str
    }
    class Rendition {
      +resolution: str
      +object_key: str
      +status: str
    }
    VideoService --> UploadManager
    VideoService --> VideoRepository
    VideoService --> VideoProcessor
    UploadManager --> ObjectStorage
    VideoProcessor --> ObjectStorage
    Video o-- Rendition
```

## 5. Upload and playback flow

```mermaid
flowchart TD
    A[Creator requests upload] --> B[Authorize and create video record]
    B --> C[Upload original to object storage]
    C --> D[Mark video as processing]
    D --> E[Background transcoding worker]
    E --> F{Required renditions ready?}
    F -- No --> G[Retry or mark failed]
    F -- Yes --> H[Mark video ready]
    I[Viewer requests playback] --> J[Check visibility and permissions]
    J --> K{Can view?}
    K -- No --> L[Return forbidden or not found]
    K -- Yes --> M[Return playback manifest]
    M --> N[CDN streams media chunks]
```

## 6. Suggested Python interface

```python
class VideoService:
    def start_upload(self, owner_id: str, metadata: dict) -> str: ...
    def complete_upload(self, video_id: str) -> None: ...
    def get_playback_info(self, video_id: str, viewer_id: str) -> dict: ...
```

Keep business logic independent from HTTP, storage, and transcoding vendors. Define interfaces for those external dependencies.

## 7. Implement in this order

1. Define Video, Upload, and Rendition models and valid state transitions.
2. Implement metadata CRUD and ownership checks.
3. Create a fake object-storage adapter.
4. Implement a fake transcoder that creates rendition records.
5. Add a background-job abstraction.
6. Return playback metadata only for READY videos.
7. Add view/like events separately from the playback request path.
8. Add a real API or storage integration only after the core flow works.

## 8. Tests

- Users cannot upload as another creator.
- A video cannot be published before processing completes.
- Failed processing moves to FAILED and can be retried.
- Private videos are not visible to unauthorized viewers.
- Playback information lists only available renditions.
- Duplicate completion events do not corrupt state.
- Storage failures do not leave a video falsely marked READY.

## 9. Run and extend

From the repository root, install dependencies with `pip install -r requirements.txt` and run `pytest`. Use fake storage and processing adapters in unit tests.

**Extensions:** resumable multipart uploads, adaptive bitrate streaming, CDN, thumbnails, recommendations, comments, moderation, and analytics pipelines.

## 10. Trade-offs

Video bytes belong in object storage, not a relational database. Transcoding is asynchronous and compute-heavy. A CDN reduces origin load, but cache invalidation and private-video access control need deliberate design.
