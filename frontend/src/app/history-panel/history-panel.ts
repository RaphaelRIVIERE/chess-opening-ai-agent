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

  @Output() loadFen = new EventEmitter<string>();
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

  selectOpening(id: string): void {
    this.error.set(null);
    this.selectedId.set(id);

    this.history.getTrackedOpening(id).subscribe({
      next: (tracked) => {
        this.openingSelected.emit(tracked);
        // On reprend là où on en était : la dernière position enregistrée.
        const lastStep = tracked.steps[tracked.steps.length - 1];
        if (lastStep) {
          this.loadFen.emit(lastStep.fen);
        }
      },
      error: () => {
        this.error.set('Impossible de charger cette ouverture.');
      },
    });
  }
}
