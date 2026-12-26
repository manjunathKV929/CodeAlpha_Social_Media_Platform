# Like and Follow System

## Likes
- A user may like a post once.
- A second request must not create a duplicate.
- Unliking removes only the current user's like.
- Enforce `UniqueConstraint(user, post)` in the database.
- Derive the count from persisted rows or a safely maintained counter.
- Make operations safe under concurrent requests using constraints and appropriate transaction handling.

## Follows
- `follower` is the user initiating the relationship.
- `following` is the target account.
- Reject self-follow.
- Prevent duplicate follows with a database unique constraint.
- Follow/unfollow must be authenticated.
- Derive follower/following counts from persisted relationships.
- Use pagination for relationship lists.

## Feed behavior
The home feed includes posts by the current user and users they follow, newest first. Use database-level filtering and pagination. Do not fetch every post and filter it in JavaScript.

## Edge cases
Test repeated clicks, concurrent requests, deleted accounts, deleted posts, unauthenticated requests and invalid IDs.
