# Database Schema

## 1. User
Use Django's built-in User model for authentication. If custom user requirements are needed, define a custom user model before the first migration.

Relevant fields: username (unique), email, password hash, first_name, last_name, is_active, date_joined.

## 2. Profile
- `user`: OneToOneField(User, on_delete=CASCADE, related_name="profile")
- `display_name`: optional bounded string
- `bio`: optional text with a documented maximum
- `avatar`: optional ImageField
- `website`: optional URLField
- `location`: optional bounded string
- `created_at`, `updated_at`

Create profiles reliably using an explicit registration service or a tested signal. Avoid silently swallowing profile-creation errors.

## 3. Post
- `author`: ForeignKey(User, on_delete=CASCADE, related_name="posts")
- `content`: TextField with application-level maximum length
- `image`: optional ImageField
- `created_at`, `updated_at`

Indexes: `(created_at)` and `(author, created_at)` where useful.

## 4. Comment
- `post`: ForeignKey(Post, on_delete=CASCADE, related_name="comments")
- `author`: ForeignKey(User, on_delete=CASCADE, related_name="comments")
- `content`: TextField with a documented maximum
- `created_at`, `updated_at`

Index `(post, created_at)`.

## 5. Like
- `post`: ForeignKey(Post, on_delete=CASCADE, related_name="likes")
- `user`: ForeignKey(User, on_delete=CASCADE, related_name="likes")
- `created_at`
- UniqueConstraint on `(user, post)`.

## 6. Follow
- `follower`: ForeignKey(User, on_delete=CASCADE, related_name="following_relationships")
- `following`: ForeignKey(User, on_delete=CASCADE, related_name="follower_relationships")
- `created_at`
- UniqueConstraint on `(follower, following)`.
- CheckConstraint preventing `follower == following`.

## 7. Integrity and deletion
- Deleting a user should follow documented privacy/data-retention expectations. The simple project may cascade owned content; explain this behavior.
- Deleting a post cascades its comments and likes.
- Use database constraints in addition to form/API validation.
- Never accept like counts, follower counts or ownership from the browser as authoritative values.

## 8. Migrations
Commit migration files. Run `makemigrations` and `migrate` after model changes. Do not edit an already-applied migration casually; create a new migration.
