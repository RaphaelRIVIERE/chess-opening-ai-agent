import { Component, Input } from '@angular/core';
import { AnalyzeResponse } from '../agent';

@Component({
  imports: [],
  selector: 'app-recommendations',
  styleUrl: './recommendations.css',
  templateUrl: './recommendations.html',
})
export class Recommendations {
  @Input() analysis: AnalyzeResponse | null = null;
  @Input() loading = false;
}
