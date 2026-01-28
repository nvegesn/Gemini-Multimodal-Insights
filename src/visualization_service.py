
import matplotlib.pyplot as plt
from IPython.display import HTML, display, Audio
import pandas as pd
import io
from .interfaces import IReportGenerator

class VisualizationService(IReportGenerator):
    """Service for visualizing data and generating reports."""

    def generate_report(self, data: pd.DataFrame) -> None:
        if data.empty:
            print("No data to visualize.")
            return

        try:
            sentiment = data["sentiment"].tolist()
            count = data["count"].tolist()

            # Plot
            plt.figure(figsize=(10, 6))
            plt.bar(sentiment, count, color='skyblue')
            plt.xlabel("Sentiment")
            plt.ylabel("Total Count")
            plt.title("Bar Chart from BigQuery Data")
            plt.show() # Note: This might not show in non-interactive environments without a display
            
            # HTML Table
            if len(count) >= 2:
                self._display_sentiment_table(count)

        except Exception as e:
            print(f"Error generating report: {e}")

    def _display_sentiment_table(self, count: list) -> None:
        html_counts = f"""
        <table style="border-collapse: collapse; width: 25%; padding: 10px;">
        <thead>
        <tr style="background-color: #f2f2f2;">
        <th style="padding: 10px; text-align: left;">Negative</th>
        <th style="padding: 10px; text-align: left;">Positive</th>
        </tr>
        </thead>
        <tbody>
        <tr style="padding: 10px;">
        <td style="padding: 10px; color: red">{count[0]}</td>
        <td style="padding: 10px; color: green">{count[1]}</td>
        </tr>
        </tbody>
        </table>
        """
        self.display_html(html_counts)

    def display_html(self, html_content: str) -> None:
        display(HTML(html_content))

    def play_audio(self, audio_bytes: bytes) -> None:
        display(Audio(audio_bytes, rate=44100, autoplay=True))
