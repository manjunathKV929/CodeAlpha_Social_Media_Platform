# Posts and Comments

## Posts
- Authenticated users can create a post with text and an optional image.
- Text must contain non-whitespace content if no image-only posts are allowed.
- Set and enforce a maximum content length.
- Only the author can edit or delete a post.
- Display author, timestamp, content, optional image and derived like/comment counts.
- Paginate feed results.
- Escape user-generated text in templates and avoid unsafe HTML rendering.

## Image uploads
- Accept only approved raster image formats.
- Validate actual file content and successful image decoding.
- Enforce a configurable file-size limit.
- Generate safe storage names; do not trust user-supplied paths.
- Do not execute uploaded files.
- Consider image dimension limits and production storage controls.
- Delete replaced/orphaned media safely where appropriate.

## Comments
- Authenticated users can add comments to existing posts.
- Enforce a maximum comment length and reject blank content.
- Users can delete only their own comments.
- Return a clear not-found response for deleted posts.
- Paginate comments if volume requires it.

## Display behavior
Use consistent timestamps and provide accessible image alt text where possible. Handle missing images and empty comment lists gracefully.
