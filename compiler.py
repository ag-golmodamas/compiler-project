"""
C-minus Compiler - Scanner (Lexical Analyzer)
Programming Assignment I
Spring 2026 - Sharif University of Technology

Authors: [Your Full Name(s)]
Student Number(s): [Your Student Number(s)]
References: 
- Compilers: Principles, Techniques, and Tools (Dragon Book)
- Modern Compiler Implementation in Python
"""

import sys
from enum import Enum, auto

class TokenType(Enum):
    """Enumeration of all token types for C-minus language"""
    NUM = auto()
    ID = auto()
    KEYWORD = auto()
    SYMBOL = auto()
    COMMENT = auto()
    WHITESPACE = auto()

class Scanner:
    """Lexical analyzer for C-minus programming language"""
    
    # Keywords in C-minus
    KEYWORDS = {
        'if', 'else', 'void', 'int', 'while', 'break', 
        'return', 'goto', 'switch', 'case', 'default', 'for'
    }
    
    # Single character symbols
    SINGLE_CHAR_SYMBOLS = {
        ';', ':', ',', '[', ']', '(', ')', '{', '}',
        '+', '-', '*', '<'
    }
    
    # Valid identifier characters
    ID_START = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')
    ID_CHAR = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_')
    
    # Valid digits
    DIGITS = set('0123456789')
    
    # Whitespace characters
    WHITESPACE_CHARS = {' ', '\n', '\r', '\t', '\v', '\f'}
    
    def __init__(self, input_file='input.txt'):
        """Initialize the scanner with input file"""
        self.input_file = input_file
        self.source_code = ""
        self.position = 0
        self.line_number = 1
        self.tokens = []
        self.lexical_errors = []
        self.symbol_table = {}
        self.next_symbol_index = 1
        
        # Initialize symbol table with keywords in the specific order
        keyword_order = [
            'break', 'else', 'for', 'if', 'int', 'return', 'void',
            'goto', 'switch', 'case', 'default', 'while'
        ]
        for keyword in keyword_order:
            if keyword in self.KEYWORDS:
                self._add_to_symbol_table(keyword)
    
    def _add_to_symbol_table(self, lexeme):
        """Add a lexeme to the symbol table if not already present"""
        if lexeme not in self.symbol_table:
            self.symbol_table[lexeme] = self.next_symbol_index
            self.next_symbol_index += 1
        return self.symbol_table[lexeme]
    
    def read_input(self):
        """Read the input file"""
        try:
            with open(self.input_file, 'r', encoding='utf-8') as file:
                self.source_code = file.read()
        except FileNotFoundError:
            print(f"Error: Input file '{self.input_file}' not found.")
            sys.exit(1)
        except Exception as e:
            print(f"Error reading input file: {e}")
            sys.exit(1)
    
    def get_current_char(self):
        """Get the current character without advancing"""
        if self.position < len(self.source_code):
            return self.source_code[self.position]
        return None
    
    def advance(self):
        """Advance to the next character"""
        if self.position < len(self.source_code):
            char = self.source_code[self.position]
            self.position += 1
            if char == '\n':
                self.line_number += 1
            return char
        return None
    
    def is_separator(self, char):
        """Check if a character is a valid token separator"""
        if char is None:
            return True
        if char in self.WHITESPACE_CHARS:
            return True
        if char in self.SINGLE_CHAR_SYMBOLS:
            return True
        if char in {'/', '*', '='}:
            return True
        return False
    
    def can_start_token(self, char):
        """Check if a character can start a valid token"""
        if char is None:
            return False
        if char in self.DIGITS:
            return True
        if char in self.ID_START:
            return True
        if char in self.SINGLE_CHAR_SYMBOLS:
            return True
        if char in {'/', '*', '='}:
            return True
        return False
    
    def scan_token(self):
        """Scan the next token from the input"""
        while self.position < len(self.source_code):
            current = self.get_current_char()
            token_line = self.line_number
            
            # Skip whitespace
            if current in self.WHITESPACE_CHARS:
                self.advance()
                continue
            
            # Handle numbers
            if current in self.DIGITS:
                return self._scan_number()
            
            # Handle identifiers and keywords
            if current in self.ID_START:
                return self._scan_identifier_or_keyword()
            
            # Handle '/' specially
            if current == '/':
                return self._handle_slash()
            
            # Handle '*' specially
            if current == '*':
                return self._handle_star()
            
            # Handle '='
            if current == '=':
                return self._handle_equal()
            
            # Handle single character symbols
            if current in self.SINGLE_CHAR_SYMBOLS:
                self.advance()
                return (token_line, TokenType.SYMBOL, current)
            
            # Handle invalid characters
            return self._handle_invalid_start()
        
        return None
    
    def _scan_number(self):
        """Scan a number token"""
        lexeme = []
        token_line = self.line_number
        
        # Collect all digits
        while self.position < len(self.source_code):
            current = self.get_current_char()
            if current in self.DIGITS:
                lexeme.append(self.advance())
            else:
                break
        
        num_str = ''.join(lexeme)
        
        # Check for invalid number: leading zero (but not just "0")
        if len(num_str) > 1 and num_str[0] == '0':
            # Check if followed by a letter - consume it as part of error
            if self.position < len(self.source_code):
                next_char = self.get_current_char()
                if next_char in self.ID_START or next_char == '_':
                    lexeme.append(self.advance())
                    while self.position < len(self.source_code):
                        current = self.get_current_char()
                        if current in self.ID_CHAR:
                            lexeme.append(self.advance())
                        else:
                            break
            
            error_str = ''.join(lexeme)
            self.lexical_errors.append({
                'line': token_line,
                'text': error_str,
                'message': 'Invalid number'
            })
            return None
        
        # Check if the number is immediately followed by a letter or underscore (invalid number)
        if self.position < len(self.source_code):
            next_char = self.get_current_char()
            if next_char in self.ID_START or next_char == '_':
                # This is an invalid number - consume the invalid part
                lexeme.append(self.advance())
                
                # Continue consuming any additional ID characters
                while self.position < len(self.source_code):
                    current = self.get_current_char()
                    if current in self.ID_CHAR:
                        lexeme.append(self.advance())
                    else:
                        break
                
                error_str = ''.join(lexeme)
                self.lexical_errors.append({
                    'line': token_line,
                    'text': error_str,
                    'message': 'Invalid number'
                })
                return None
        
        # Valid number
        return (token_line, TokenType.NUM, num_str)
    
    def _scan_identifier_or_keyword(self):
        """Scan an identifier or keyword token"""
        lexeme = []
        token_line = self.line_number
        
        # Collect valid identifier characters
        while self.position < len(self.source_code):
            current = self.get_current_char()
            if current in self.ID_CHAR:
                lexeme.append(self.advance())
            else:
                break
        
        ident_str = ''.join(lexeme)
        
        # Check for invalid characters after the identifier
        if self.position < len(self.source_code):
            current = self.get_current_char()
            # If the next character is not a valid token separator, it's an error
            if not self.is_separator(current):
                # Consume the invalid character
                lexeme.append(self.advance())
                
                # Continue consuming until we find a separator
                while self.position < len(self.source_code):
                    current = self.get_current_char()
                    if self.is_separator(current):
                        break
                    lexeme.append(self.advance())
                
                error_str = ''.join(lexeme)
                self.lexical_errors.append({
                    'line': token_line,
                    'text': error_str,
                    'message': 'Invalid input'
                })
                return None
        
        # It's a valid identifier or keyword
        if ident_str in self.KEYWORDS:
            token_type = TokenType.KEYWORD
        else:
            token_type = TokenType.ID
        
        # Add to symbol table
        self._add_to_symbol_table(ident_str)
        
        return (token_line, token_type, ident_str)
    
    def _handle_slash(self):
        """Handle '/' character"""
        token_line = self.line_number
        self.advance()  # Consume '/'
        
        next_char = self.get_current_char()
        
        if next_char == '/':
            # Line comment
            self.advance()  # Consume second '/'
            self._scan_line_comment()
            return None
        elif next_char == '*':
            # Block comment
            self.advance()  # Consume '*'
            self._scan_block_comment(token_line)
            return None
        else:
            # Division symbol
            return (token_line, TokenType.SYMBOL, '/')
    
    def _handle_star(self):
        """Handle '*' character"""
        token_line = self.line_number
        self.advance()  # Consume '*'
        
        next_char = self.get_current_char()
        
        if next_char == '/':
            # Unmatched comment end
            self.advance()  # Consume '/'
            self.lexical_errors.append({
                'line': token_line,
                'text': '*/',
                'message': 'Unmatched comment'
            })
            return None
        else:
            # Multiplication symbol
            return (token_line, TokenType.SYMBOL, '*')
    
    def _handle_equal(self):
        """Handle '=' character"""
        token_line = self.line_number
        self.advance()  # Consume '='
        
        next_char = self.get_current_char()
        
        if next_char == '=':
            self.advance()  # Consume second '='
            return (token_line, TokenType.SYMBOL, '==')
        else:
            return (token_line, TokenType.SYMBOL, '=')
    
    def _scan_line_comment(self):
        """Scan a line comment (// ...)"""
        while self.position < len(self.source_code):
            char = self.get_current_char()
            if char == '\n':
                break
            self.advance()
    
    def _scan_block_comment(self, start_line):
        """Scan a block comment (/* ... */)"""
        # Remember the start of the comment for error reporting
        comment_start = self.position - 2  # Position after /* was consumed
        
        while self.position < len(self.source_code):
            char = self.advance()
            if char == '*' and self.get_current_char() == '/':
                self.advance()  # Consume the '/'
                return  # Comment ended successfully
        
        # Unclosed comment error - extract first 7 characters after /* plus the /* itself
        # Take /* plus up to 7 more characters
        comment_end = min(comment_start + 9, len(self.source_code))  # /* (2) + 7 chars
        comment_text = self.source_code[comment_start:comment_end]
        
        if len(self.source_code) > comment_start + 9:
            error_text = comment_text + '...'
        else:
            error_text = comment_text + '...'
        
        self.lexical_errors.append({
            'line': start_line,
            'text': error_text,
            'message': 'Unclosed comment'
        })

    def _handle_invalid_start(self):
        """Handle an invalid starting character - only consume the invalid character"""
        token_line = self.line_number
        error_char = self.advance()  # Consume only the invalid character
        
        self.lexical_errors.append({
            'line': token_line,
            'text': error_char,
            'message': 'Invalid input'
        })
        
        return None
    
    def tokenize(self):
        """Tokenize the entire input file"""
        self.read_input()
        
        while self.position < len(self.source_code):
            token = self.scan_token()
            if token:
                self.tokens.append(token)
        
        return self.tokens
    
    def write_tokens(self, filename='tokens.txt'):
        """Write tokens to output file with exact format matching test cases"""
        lines = {}
        for line_num, token_type, token_string in self.tokens:
            if line_num not in lines:
                lines[line_num] = []
            lines[line_num].append((token_type, token_string))
        
        try:
            with open(filename, 'w', encoding='utf-8') as file:
                for line_num in sorted(lines.keys()):
                    file.write(f"{line_num}.\t")
                    token_pairs = []
                    for token_type, token_string in lines[line_num]:
                        token_pairs.append(f"({token_type.name}, {token_string})")
                    file.write(' '.join(token_pairs))
                    file.write(' \n')
        except Exception as e:
            print(f"Error writing tokens file: {e}")
    
    def write_symbol_table(self, filename='symbol_table.txt'):
        """Write symbol table with exact format matching test cases"""
        try:
            with open(filename, 'w', encoding='utf-8') as file:
                sorted_table = sorted(self.symbol_table.items(), key=lambda x: x[1])
                for lexeme, index in sorted_table:
                    file.write(f"{index}.\t{lexeme}\n")
        except Exception as e:
            print(f"Error writing symbol table: {e}")
    
    def write_lexical_errors(self, filename='lexical_errors.txt'):
        """Write lexical errors with exact format matching test cases"""
        try:
            with open(filename, 'w', encoding='utf-8') as file:
                if not self.lexical_errors:
                    file.write("There is no lexical error.\n")
                else:
                    for error in self.lexical_errors:
                        file.write(f"{error['line']}.\t({error['text']}, {error['message']})\n")
        except Exception as e:
            print(f"Error writing lexical errors: {e}")
    
    def get_next_token(self):
        """Get the next token from the input (for parser interface)"""
        if self.position < len(self.source_code):
            return self.scan_token()
        return None

def main():
    """Main function to run the scanner"""
    scanner = Scanner('input.txt')
    scanner.tokenize()
    
    scanner.write_tokens('tokens.txt')
    scanner.write_symbol_table('symbol_table.txt')
    scanner.write_lexical_errors('lexical_errors.txt')
    
    print("Scanner completed successfully.")
    print(f"Tokens generated: {len(scanner.tokens)}")
    print(f"Symbol table entries: {len(scanner.symbol_table)}")
    print(f"Lexical errors: {len(scanner.lexical_errors)}")

if __name__ == "__main__":
    main()