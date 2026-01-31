from .models import Note

class NoteRepository:
    def get_active_notes_by_user(self, user):
        return Note.objects.filter(
            user=user,
            is_archived=False
        )
