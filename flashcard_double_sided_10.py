#!/usr/bin/env python3
"""
Double-Sided Flashcard Generator - 10 Cards Per Page
Creates printable flashcards with terms on front and definitions on back
10 cards per page (2x5) on US Letter (8.5x11 inches) for double-sided printing
No margins for maximum card size
"""

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib.colors import black, gray, lightgrey
import textwrap
import sys
import math

class DoubleSidedFlashcardGenerator:
    def __init__(self, output_filename="flashcards_double_sided.pdf"):
        """Initialize the flashcard generator with page settings"""
        self.output_filename = output_filename
        self.page_width, self.page_height = letter  # 8.5 x 11 inches
        
        # Card layout: 2 columns x 5 rows = 10 cards per page
        self.cards_per_row = 2
        self.cards_per_col = 5
        self.cards_per_page = self.cards_per_row * self.cards_per_col
        
        # No margins - use full page
        self.margin_top = 0
        self.margin_bottom = 0
        self.margin_left = 0
        self.margin_right = 0
        
        # Calculate card dimensions - full page divided by grid
        self.card_width = self.page_width / self.cards_per_row
        self.card_height = self.page_height / self.cards_per_col
        
        # Card padding (internal padding for text)
        self.card_padding = 0.15 * inch
        
        # Text area within card
        self.text_width = self.card_width - (2 * self.card_padding)
        self.text_height = self.card_height - (2 * self.card_padding)
        
        # Create canvas
        self.canvas = canvas.Canvas(self.output_filename, pagesize=letter)
        
    def calculate_font_size_for_term(self, text):
        """Calculate optimal font size for term (front of card)"""
        # Terms should be large and centered
        max_size = 16
        min_size = 11
        
        for font_size in range(max_size, min_size - 1, -1):
            avg_char_width = font_size * 0.5
            line_height = font_size * 1.3
            
            chars_per_line = int(self.text_width / avg_char_width)
            if chars_per_line <= 0:
                chars_per_line = 15
            
            wrapped_lines = textwrap.wrap(text, width=chars_per_line)
            
            total_height = len(wrapped_lines) * line_height
            if total_height <= self.text_height * 0.7:  # Use 70% of available height
                return font_size, wrapped_lines
        
        # Use minimum size if nothing else fits
        chars_per_line = int(self.text_width / (min_size * 0.5))
        wrapped_lines = textwrap.wrap(text, width=chars_per_line)
        
        # Truncate if needed
        max_lines = int(self.text_height * 0.7 / (min_size * 1.3))
        if len(wrapped_lines) > max_lines:
            wrapped_lines = wrapped_lines[:max_lines-1]
            wrapped_lines.append("...")
        
        return min_size, wrapped_lines
    
    def calculate_font_size_for_definition(self, text):
        """Calculate optimal font size for definition (back of card)"""
        max_size = 12
        min_size = 7
        
        for font_size in range(max_size, min_size - 1, -1):
            avg_char_width = font_size * 0.5
            line_height = font_size * 1.2
            
            chars_per_line = int(self.text_width / avg_char_width)
            if chars_per_line <= 0:
                chars_per_line = 20
            
            # Split by sentences for better wrapping
            sentences = text.replace('. ', '.\n').split('\n')
            wrapped_lines = []
            for sentence in sentences:
                if sentence.strip():
                    wrapped = textwrap.wrap(sentence.strip(), width=chars_per_line)
                    wrapped_lines.extend(wrapped)
            
            total_height = len(wrapped_lines) * line_height
            if total_height <= self.text_height * 0.85:  # Use 85% of available height
                return font_size, wrapped_lines
        
        # Use minimum size and truncate if needed
        chars_per_line = int(self.text_width / (min_size * 0.5))
        sentences = text.replace('. ', '.\n').split('\n')
        wrapped_lines = []
        for sentence in sentences:
            if sentence.strip():
                wrapped = textwrap.wrap(sentence.strip(), width=chars_per_line)
                wrapped_lines.extend(wrapped)
        
        max_lines = int(self.text_height * 0.85 / (min_size * 1.2))
        if len(wrapped_lines) > max_lines:
            wrapped_lines = wrapped_lines[:max_lines-1]
            wrapped_lines.append("...")
        
        return min_size, wrapped_lines
    
    def draw_card_front(self, x, y, term, card_number=None):
        """Draw the front of a flashcard (term only)"""
        # Draw card border with dashed lines for cutting guides
        self.canvas.setStrokeColor(gray)
        self.canvas.setLineWidth(0.5)
        self.canvas.setDash([3, 3])  # Dashed line for cutting
        self.canvas.rect(x, y, self.card_width, self.card_height)
        self.canvas.setDash([])  # Reset to solid line
        
        # Calculate font size and wrap text
        font_size, wrapped_lines = self.calculate_font_size_for_term(term)
        
        # Center the term vertically and horizontally
        total_text_height = len(wrapped_lines) * font_size * 1.3
        start_y = y + (self.card_height + total_text_height) / 2 - font_size
        
        self.canvas.setFont("Helvetica-Bold", font_size)
        self.canvas.setFillColor(black)
        
        for line in wrapped_lines:
            # Center each line horizontally
            text_width = self.canvas.stringWidth(line, "Helvetica-Bold", font_size)
            text_x = x + (self.card_width - text_width) / 2
            self.canvas.drawString(text_x, start_y, line)
            start_y -= font_size * 1.3
        
        # Add small card number in corner for reference (optional)
        if card_number:
            self.canvas.setFont("Helvetica", 6)
            self.canvas.setFillColor(lightgrey)
            self.canvas.drawString(x + 3, y + 3, str(card_number))
    
    def draw_card_back(self, x, y, definition, card_number=None):
        """Draw the back of a flashcard (definition only)"""
        # Draw card border with dashed lines
        self.canvas.setStrokeColor(gray)
        self.canvas.setLineWidth(0.5)
        self.canvas.setDash([3, 3])  # Dashed line for cutting
        self.canvas.rect(x, y, self.card_width, self.card_height)
        self.canvas.setDash([])  # Reset to solid line
        
        # Calculate font size and wrap text
        font_size, wrapped_lines = self.calculate_font_size_for_definition(definition)
        
        # Start text near the top of the card with padding
        start_y = y + self.card_height - self.card_padding - font_size
        
        self.canvas.setFont("Helvetica", font_size)
        self.canvas.setFillColor(black)
        
        for line in wrapped_lines:
            if start_y < (y + self.card_padding):
                break
            self.canvas.drawString(x + self.card_padding, start_y, line)
            start_y -= font_size * 1.2
        
        # Add small card number in corner for reference (optional)
        if card_number:
            self.canvas.setFont("Helvetica", 6)
            self.canvas.setFillColor(lightgrey)
            # Note: For back side, position is mirrored
            self.canvas.drawString(x + self.card_width - 15, y + 3, str(card_number))
    
    def generate_pdf(self, flashcard_data):
        """Generate the PDF with all flashcards (double-sided)"""
        total_cards = len(flashcard_data)
        total_pages_needed = math.ceil(total_cards / self.cards_per_page)
        
        # We need pairs of pages (front and back)
        total_sheet_pairs = total_pages_needed
        
        print(f"Generating {total_cards} flashcards...")
        print(f"Layout: {self.cards_per_row} columns × {self.cards_per_col} rows = {self.cards_per_page} cards per page")
        print(f"Card size: {self.card_width/inch:.2f}\" × {self.card_height/inch:.2f}\"")
        print(f"This will create {total_sheet_pairs * 2} pages ({total_sheet_pairs} sheets when printed double-sided)")
        
        for sheet_num in range(total_sheet_pairs):
            # Calculate which cards go on this sheet
            start_card_idx = sheet_num * self.cards_per_page
            end_card_idx = min(start_card_idx + self.cards_per_page, total_cards)
            
            # FRONT PAGE (Terms)
            for card_idx in range(start_card_idx, end_card_idx):
                position_on_page = card_idx % self.cards_per_page
                row = position_on_page // self.cards_per_row
                col = position_on_page % self.cards_per_row
                
                # Calculate x, y coordinates
                x = self.margin_left + (col * self.card_width)
                y = self.page_height - self.margin_top - ((row + 1) * self.card_height)
                
                term = flashcard_data[card_idx][0]
                self.draw_card_front(x, y, term, card_idx + 1)
            
            # Add small page indicator at bottom
            self.canvas.setFont("Helvetica", 7)
            self.canvas.setFillColor(lightgrey)
            self.canvas.drawString(self.page_width / 2 - 30, 5, 
                                  f"Sheet {sheet_num + 1} Front")
            
            self.canvas.showPage()
            
            # BACK PAGE (Definitions)
            # Note: For proper alignment when flipped, we need to mirror the horizontal positions
            for card_idx in range(start_card_idx, end_card_idx):
                position_on_page = card_idx % self.cards_per_page
                row = position_on_page // self.cards_per_row
                col = position_on_page % self.cards_per_row
                
                # Mirror the column position for back side
                mirrored_col = (self.cards_per_row - 1) - col
                
                # Calculate x, y coordinates with mirrored column
                x = self.margin_left + (mirrored_col * self.card_width)
                y = self.page_height - self.margin_top - ((row + 1) * self.card_height)
                
                definition = flashcard_data[card_idx][1]
                self.draw_card_back(x, y, definition, card_idx + 1)
            
            # Add small page indicator at bottom
            self.canvas.setFont("Helvetica", 7)
            self.canvas.setFillColor(lightgrey)
            self.canvas.drawString(self.page_width / 2 - 30, 5, 
                                  f"Sheet {sheet_num + 1} Back")
            
            self.canvas.showPage()
        
        # Save the PDF
        self.canvas.save()
        print(f"✓ PDF saved to: {self.output_filename}")

def parse_input_file(filename):
    """Parse the tab-separated input file"""
    flashcards = []
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                
                # Split by tab
                parts = line.split('\t')
                if len(parts) != 2:
                    print(f"Warning: Line {line_num} doesn't have exactly 2 tab-separated fields")
                    continue
                
                term, definition = parts
                flashcards.append((term.strip(), definition.strip()))
    
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading file: {e}")
        sys.exit(1)
    
    return flashcards

def main():
    """Main function"""
    # Check command line arguments
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
        output_file = sys.argv[2] if len(sys.argv) > 2 else "flashcards_10_per_page.pdf"
        
        print(f"Reading terms and definitions from: {input_file}")
        flashcard_data = parse_input_file(input_file)
    else:
        print("Usage: python flashcard_double_sided_10.py <input_file.txt> [output_file.pdf]")
        print("Input file should contain tab-separated terms and definitions, one per line")
        print("\nFEATURES:")
        print("• 10 cards per page (2×5 layout)")
        print("• No margins - maximum card size")
        print("• Double-sided printing ready")
        print("\nPRINTING INSTRUCTIONS:")
        print("1. Print using 'Print on Both Sides' or 'Duplex' setting")
        print("2. Choose 'Flip on Short Edge' or 'Short-Edge Binding'")
        print("3. Print at 100% scale (no scaling/fit to page)")
        print("4. After printing, cut along the dashed lines")
        sys.exit(1)
    
    if not flashcard_data:
        print("Error: No valid flashcard data found")
        sys.exit(1)
    
    # Generate PDF
    generator = DoubleSidedFlashcardGenerator(output_file)
    generator.generate_pdf(flashcard_data)
    
    print("\n📋 PRINTING INSTRUCTIONS:")
    print("1. Print using 'Print on Both Sides' or 'Duplex' setting")
    print("2. Choose 'Flip on Short Edge' or 'Short-Edge Binding'")
    print("3. IMPORTANT: Print at 100% scale (no scaling/fit to page)")
    print("4. After printing, cut along the dashed lines")
    print("5. Each card will have the term on one side and definition on the other")

if __name__ == "__main__":
    main()
