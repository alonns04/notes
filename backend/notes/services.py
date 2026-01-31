from .repositories import NoteRepository

class NoteService:
    def __init__(self):
        self.repo = NoteRepository()

    def get_dashboard_notes(self, user):
        return self.repo.get_active_notes_by_user(user)
