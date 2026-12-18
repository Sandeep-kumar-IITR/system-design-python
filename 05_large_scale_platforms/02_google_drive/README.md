# Google Drive-Style File Storage

Design a cloud drive where users upload files, organize them into folders, share them, and retrieve previous versions.

## 1. Understand the two kinds of data

- **Metadata:** file name, owner, folder, permissions, size, version, and timestamps.
- **File bytes:** the actual content stored in object storage.

Keep large binary data out of the metadata database. The first implementation can use a local temporary directory as a fake object store.

## 2. Requirements

- Upload and download files.
- Create folders and move or rename items.
- Share with users using viewer/editor roles.
- Maintain file versions.
- Enforce permissions on every read and write.
- Support large uploads in chunks as a later milestone.

Quality goals: durable storage, secure sharing, predictable metadata updates, and recovery from partial failures.

## 3. Core data model

- **DriveItem:** ID, name, owner ID, parent folder ID, type, timestamps.
- **FileVersion:** version ID, item ID, object key, size, checksum, created time.
- **Permission:** item ID, principal ID, role.
- **UploadSession:** ID, item ID, expected size, received parts, status.

Roles: owner, editor, and viewer. Define exactly which operations each role may perform.

## 4. Class diagram

```mermaid
classDiagram
    class DriveService {
      +upload(user, folder, file)
      +download(user, file_id)
      +share(owner, file_id, user, role)
      +list_folder(user, folder_id)
      +create_folder(user, parent_id, name)
    }
    class DriveItem {
      +id: str
      +name: str
      +owner_id: str
      +parent_id: str
      +item_type: str
    }
    class FileVersion {
      +version_id: str
      +object_key: str
      +size: int
      +checksum: str
    }
    class Permission {
      +principal_id: str
      +role: str
    }
    class MetadataRepository
    class ObjectStorage {
      <<interface>>
      +put(key, bytes)
      +get(key) bytes
    }
    class PermissionService {
      +can_read(user, item) bool
      +can_write(user, item) bool
    }
    DriveService --> MetadataRepository
    DriveService --> ObjectStorage
    DriveService --> PermissionService
    DriveItem o-- FileVersion
    DriveItem o-- Permission
```

## 5. Upload and download flow

```mermaid
flowchart TD
    A[User uploads file] --> B[Authenticate and authorize folder]
    B --> C[Validate name and size]
    C --> D[Store bytes in object storage]
    D --> E[Calculate checksum and create version]
    E --> F[Save metadata]
    F --> G[Return file details]
    H[User requests download] --> I[Load metadata]
    I --> J[Check permission]
    J --> K{Allowed?}
    K -- No --> L[Return forbidden]
    K -- Yes --> M[Fetch object bytes]
    M --> N[Return download stream]
```

## 6. Suggested Python interface

```python
class DriveService:
    def upload(self, user_id, folder_id, name, content: bytes) -> str: ...
    def download(self, user_id, file_id) -> bytes: ...
    def share(self, owner_id, file_id, target_user, role) -> None: ...
    def create_folder(self, user_id, parent_id, name) -> str: ...
```

Check permissions in the service layer for every operation. Never treat a hidden button or an unguessable ID as authorization.

## 7. Implement in this order

1. Model DriveItem, FileVersion, and Permission.
2. Implement folder creation and listing.
3. Add an ObjectStorage interface and local fake adapter.
4. Upload bytes, calculate checksum, and save metadata.
5. Add download authorization.
6. Add sharing and role checks.
7. Add version history without overwriting older object keys.
8. Handle move/rename as metadata operations.
9. Add upload sessions and chunk validation as an advanced step.

## 8. Tests

- A user can upload and download their own file.
- Viewer can read but cannot edit; editor can edit.
- An unauthorized user cannot guess a file ID and download it.
- Uploading a new version preserves the previous version.
- Folder listing returns only permitted items.
- Invalid parent folder and cyclic folder moves are rejected.
- Object-storage failure does not leave a falsely completed metadata record.
- Checksum mismatch is detected.

## 9. Run and extend

From the repository root, install dependencies with `pip install -r requirements.txt` and run `pytest`. Use temporary storage paths in tests and clean them up automatically.

**Extensions:** multipart/resumable upload, deduplication by checksum, trash/restore, search, sync clients, conflict resolution, audit logs, encryption, and sharing links.

## 10. Trade-offs and safety

Metadata and binary storage can fail independently; use explicit upload states or compensating cleanup. Checksums detect corruption but do not replace authorization. Sharing links need unguessable tokens, expiry, revocation, and optional passwords.
