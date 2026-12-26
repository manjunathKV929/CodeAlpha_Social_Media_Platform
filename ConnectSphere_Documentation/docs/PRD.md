# ConnectSphere — Product Requirements Document

## 1. Product overview
ConnectSphere is a responsive mini social networking web application. Users can create accounts, maintain profiles, publish text/image posts, comment, like posts, follow other users, and browse a personalized feed.

## 2. Goals
- Deliver a complete, demonstrable full-stack social application.
- Use HTML, CSS and vanilla JavaScript on the frontend.
- Use Django and a relational database on the backend.
- Enforce authentication, ownership and data-integrity rules on the server.
- Keep the code understandable, maintainable and suitable for an internship submission.

## 3. Target users
People who want a simple place to share updates and interact with other registered users.

## 4. Scope
### In scope
- Registration, login and logout.
- User profiles and profile editing.
- Text and image posts.
- Post editing and deletion by the author.
- Comments and deletion by the comment author.
- Like/unlike.
- Follow/unfollow.
- Followers and following lists.
- Feed containing the current user's posts and posts from followed users.
- User search by username.
- Responsive desktop and mobile layouts.
- Validation, tests and deployment documentation.

### Out of scope for the first release
- Direct messaging and group chats.
- Stories, reels and live streaming.
- Push notifications.
- Recommendation algorithms.
- Payments, ads and monetization.
- Public third-party API access.

## 5. Functional requirements
### Authentication
- A visitor can register with a unique username, email and password.
- A registered user can log in and log out.
- Passwords must be stored using Django's password hashing.
- Authenticated pages and actions must require a valid session.
- Use CSRF protection for state-changing requests.

### Profile
- Every account has one profile.
- Profile fields: display name, username (from User), bio, avatar, optional website and optional location.
- Users can edit only their own profile.
- A profile page shows public profile details, post count, followers, following and posts.

### Posts
- Authenticated users can create text posts and optionally attach one image.
- Post content must not be empty; define a documented maximum length.
- Authors can edit and delete only their own posts.
- The feed is paginated and newest-first.
- Uploaded files must be validated by type and size.

### Comments
- Authenticated users can comment on a post.
- Comments are shown in chronological order or a clearly documented consistent order.
- Comment authors can delete their own comments.
- A post owner may moderate comments only if this permission is explicitly implemented and tested.

### Likes
- Authenticated users can like or unlike a post.
- A user can have at most one like per post.
- Like count is derived from database records, not trusted client values.

### Follows
- Authenticated users can follow and unfollow other users.
- Self-following is prohibited.
- Duplicate relationships are prohibited at database level.
- Followers and following lists are viewable.

### Feed and discovery
- The home feed includes the signed-in user's posts and posts by users they follow.
- Users can search accounts by username.
- Search and feed endpoints are paginated and validated.

## 6. Non-functional requirements
- Security: enforce server-side validation and authorization.
- Reliability: use database transactions where multi-step writes require consistency.
- Performance: add appropriate indexes and pagination.
- Accessibility: semantic HTML, labels, keyboard focus and sufficient contrast.
- Responsiveness: support narrow mobile screens and desktop.
- Maintainability: separate Django apps/modules and reusable frontend functions.
- Privacy: do not expose email or private account data in public profile responses.

## 7. User journeys
1. Visitor registers, logs in and completes their profile.
2. User creates a text or image post.
3. User opens another profile and follows that account.
4. User views the feed and likes a post.
5. User comments on a post.
6. User edits their profile and manages their own content.

## 8. Acceptance criteria
- All core flows work against persisted database records.
- Duplicate likes/follows are prevented by database constraints.
- Users cannot edit or delete another user's content.
- CSRF and authentication are correctly enforced.
- Upload validation is performed on the server.
- Automated tests cover critical success and failure cases.
- No visible core action is a non-functional placeholder.
- Setup instructions work on a clean development environment.

## 9. Success measures
- A new user can register and publish a post without manual database edits.
- Follow relationships change the feed correctly.
- Like/comment counts match database records.
- Core pages remain usable on mobile and desktop.
