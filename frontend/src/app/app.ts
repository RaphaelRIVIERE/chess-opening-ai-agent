import { Component, signal } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { Chessboard } from './chessboard/chessboard';

@Component({
  imports: [RouterOutlet, Chessboard],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})
export class App {
  protected readonly title = signal('frontend');
  protected readonly fen = signal('');
}
