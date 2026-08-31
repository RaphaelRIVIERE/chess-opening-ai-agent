import { Component, EventEmitter, Input, Output } from '@angular/core';
import { AnalyzeResponse } from '../agent';

export interface MoveListItem {
  fen: string;
  san: string;
  // Analyse de la position obtenue après ce coup, réutilisée pour l'historique
  // (voir startTracking dans app.ts). Null tant que la réponse n'est pas arrivée.
  analysis: AnalyzeResponse | null;
}

@Component({
  imports: [],
  selector: 'app-move-list',
  styleUrl: './move-list.css',
  templateUrl: './move-list.html',
})
export class MoveList {
  @Input() items: MoveListItem[] = [];
  @Output() loadFen = new EventEmitter<string>();
}
