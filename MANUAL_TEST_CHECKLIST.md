# Manual test checklist

Run these checks against a dedicated test database. Do not use real member data.

- [ ] Register a member with all required fields.
- [ ] Attempt to register a member with a required field blank; expect validation.
- [ ] Add a book with a unique catalogue ID.
- [ ] Attempt to add a book with a required field blank; expect validation.
- [ ] Search by title, author and catalogue ID.
- [ ] Issue an available book; verify the 14-day due date.
- [ ] Confirm the issued book is absent from the issue dropdown.
- [ ] Return the book to the same member; verify it becomes available.
- [ ] Attempt to return a book that is not currently issued; expect rejection.
- [ ] Filter activity by a single date and by a date range.
- [ ] Verify dashboard counts after issue and return.
