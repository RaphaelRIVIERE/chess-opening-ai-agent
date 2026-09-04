import { Component, ViewChild, inject, signal } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { concatMap, of } from 'rxjs';
import { BoardChange, Chessboard } from './chessboard/chessboard';
import { HistoryPanel } from './history-panel/history-panel';
import { MoveList, MoveListItem } from './move-list/move-list';
import { Recommendations } from './recommendations/recommendations';
import { Agent, AnalyzeResponse } from './agent';
import { History, TrackedOpening } from './history';

// FEN de la position de départ, utilisée quand on démarre un suivi avant tout coup joué.
const STARTING_FEN = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';

@Component({
  imports: [RouterOutlet, Chessboard, Recommendations, HistoryPanel, MoveList],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})
export class App {
  private agent = inject(Agent);
  private history = inject(History);

  @ViewChild(Chessboard) private chessboardRef?: Chessboard;
  @ViewChild(HistoryPanel) private historyPanelRef?: HistoryPanel;

  protected readonly title = signal('frontend');
  protected readonly fen = signal('');
  protected readonly loading = signal(false);
  protected readonly error = signal<string | null>(null);
  protected readonly analysis = signal<AnalyzeResponse | null>(null);
  protected readonly trackedOpeningId = signal<string | null>(null);
  protected readonly historyError = signal<string | null>(null);
  protected readonly moveList = signal<MoveListItem[]>([]);

  onFenChange(change: BoardChange): void {
    this.fen.set(change.fen);
    this.loading.set(true);
    this.error.set(null);

    // Index du coup ajouté ci dessous, pour lui rattacher son analyse une fois
    // la réponse arrivée (voir startTracking, qui rejoue ces coups avec leur analyse).
    const moveIndex = change.reason === 'move' ? this.moveList().length : -1;
    if (change.reason === 'move') {
      this.moveList.update((items) => [
        ...items,
        { fen: change.fen, san: change.san!, analysis: null },
      ]);
    }

    this.agent.analyze(change.fen).subscribe({
      next: (response) => {
        this.analysis.set(response);
        this.loading.set(false);

        if (moveIndex >= 0) {
          this.moveList.update((items) =>
            items.map((item, index) => (index === moveIndex ? { ...item, analysis: response } : item)),
          );
        }

        const openingId = this.trackedOpeningId();
        if (openingId && change.reason === 'move' && change.san) {
          this.history.recordStep(openingId, change.fen, change.san, response).subscribe({
            error: () => {
              this.historyError.set("Impossible d'enregistrer ce coup dans l'historique.");
            },
          });
        }
      },
      error: () => {
        this.error.set("Impossible de contacter l'agent, réessaie dans un instant.");
        this.loading.set(false);
      },
    });

    switch (change.reason) {
      case 'reset':
        // Réinitialiser l'échiquier et arrête le suivi en cours
        this.moveList.set([]);
        this.trackedOpeningId.set(null);
        this.historyError.set(null);
        this.historyPanelRef?.clearSelection();
        break;
      case 'undo':
        // Une fois l'ouverture suivie, les coups sont déjà enregistrés en base :
        // reculer sur l'échiquier ne doit pas faire disparaître l'historique affiché.
        if (!this.trackedOpeningId()) {
          this.moveList.update((items) => items.slice(0, -1));
        }
        break;
      case 'load':
        // Navigation dans une séquence déjà affichée : la liste ne change pas.
        break;
    }
  }

  onLoadFen(fen: string): void {
    this.chessboardRef?.loadFen(fen);
  }

  onOpeningSelected(tracked: TrackedOpening): void {
    this.moveList.set(
      tracked.steps.map((step) => ({ fen: step.fen, san: step.move_san, analysis: null })),
    );
    // Reprendre une ouverture déjà suivie met à jour ce même suivi
    this.trackedOpeningId.set(tracked.id);

    // Rejoue les coups un par un pour que le chess.js interne du board ait un
    // vrai historique, sinon "Coup précédent" n'a rien à annuler.
    const sanMoves = tracked.steps.map((step) => step.move_san).filter((san) => san !== '');
    this.chessboardRef?.loadMoves(sanMoves);
  }

  startTracking(): void {
    this.historyError.set(null);

    const steps = this.moveList();
    if (steps.some((step) => step.analysis === null)) {
      this.historyError.set("Certains coups n'ont pas encore été analysés, réessaie dans un instant.");
      return;
    }

    // Le nom vient de l'analyse de la position actuelle (celle affichée à côté
    // du bouton) : createTrackedOpening(STARTING_FEN) seul retomberait sur "Ouverture
    // sans nom", la position de départ n'étant elle même rattachée à aucune ouverture.
    const openingName = this.analysis()?.opening_name ?? undefined;

    // On repart toujours de la vraie position de départ, puis on rejoue tous
    // les coups déjà joués pour que l'historique contienne la partie complète.
    this.history
      .createTrackedOpening(STARTING_FEN, openingName)
      .pipe(
        concatMap((tracked) =>
          steps.reduce(
            (obs, step) =>
              obs.pipe(
                concatMap(() =>
                  this.history.recordStep(tracked.id, step.fen, step.san, step.analysis!),
                ),
              ),
            of(tracked),
          ),
        ),
      )
      .subscribe({
        next: (tracked) => {
          this.trackedOpeningId.set(tracked.id);
          this.historyPanelRef?.refresh();
        },
        error: () => {
          this.historyError.set('Impossible de démarrer le suivi de cette ouverture.');
        },
      });
  }
}
