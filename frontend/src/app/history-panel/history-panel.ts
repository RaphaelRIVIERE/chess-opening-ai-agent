import { DatePipe } from '@angular/common';
import { Component, EventEmitter, OnInit, Output, inject, signal } from '@angular/core';
import { History, TrackedOpening, TrackedOpeningSummary } from '../history';

@Component({
  imports: [DatePipe],
  selector: 'app-history-panel',
  styleUrl: './history-panel.css',
  templateUrl: './history-panel.html',
})
export class HistoryPanel implements OnInit {
  private history = inject(History);

  @Output() openingSelected = new EventEmitter<TrackedOpening>();

  protected readonly openings = signal<TrackedOpeningSummary[]>([]);
  protected readonly selectedId = signal<string | null>(null);
  protected readonly loading = signal(false);
  protected readonly error = signal<string | null>(null);

  ngOnInit(): void {
    this.refresh();
  }

  refresh(): void {
    this.loading.set(true);
    this.error.set(null);

    this.history.listTrackedOpenings().subscribe({
      next: (openings) => {
        this.openings.set(openings);
        this.loading.set(false);
      },
      error: () => {
        this.error.set("Impossible de charger l'historique.");
        this.loading.set(false);
      },
    });
  }

  clearSelection(): void {
    this.selectedId.set(null);
  }

  selectOpening(id: string): void {
    this.error.set(null);
    this.selectedId.set(id);

    this.history.getTrackedOpening(id).subscribe({
      next: (tracked) => {
        // Le parent recharge le board en rejouant les coups (voir onOpeningSelected).
        this.openingSelected.emit(tracked);
      },
      error: () => {
        this.error.set('Impossible de charger cette ouverture.');
      },
    });
  }

  deleteOpening(id: string, name: string, event: Event): void {
    event.stopPropagation();
    if (!confirm(`Supprimer l'ouverture "${name}" de l'historique ?`)) {
      return;
    }

    this.error.set(null);

    this.history.deleteTrackedOpening(id).subscribe({
      next: () => {
        this.openings.update((openings) => openings.filter((opening) => opening.id !== id));
        if (this.selectedId() === id) {
          this.selectedId.set(null);
        }
      },
      error: () => {
        this.error.set('Impossible de supprimer cette ouverture.');
      },
    });
  }
}
