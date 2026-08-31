import { Component, EventEmitter, Input, Output } from '@angular/core';

export interface MoveListItem {
  fen: string;
  san: string;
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
