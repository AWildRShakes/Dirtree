# tree_generator.py
import os
import sys
import argparse
from pathlib import Path
from datetime import datetime
import pyperclip  # New import for clipboard support

class TreeGenerator:
    # Default exclusion patterns
    DEFAULT_EXCLUDE_DIRS = {
        '.git',
        '__pycache__',
        'node_modules',  # Common in JavaScript projects
        'venv',         # Common Python virtual environment
        'env',          # Another common virtual environment name
        '.pytest_cache',
        '.obsidian',    # Obsidian.md directory
        
    }
    
    DEFAULT_EXCLUDE_FILES = {
        '*.pyc',
        '*.pyo',
        '*.pyd',
        '.DS_Store',    # MacOS system file
        'Thumbs.db',    # Windows system file
        '*.swp',        # Vim swap files
        '.env',         # Environment variables file
        '*.log',        # Log files
        '.gitignore',
        'directory_tree.txt',
        '*.jpg',
        '*.jpeg',
        '*.png',
        '*.gif',
        '*.mp4',
        '*.mov',
        '*.avi',
        '*.mp3',
        '*.wav',
        '*.doc*',
        '*.xls*',
        '*.pdf',
        '*.pb',
        '*.gz',
        '*events.out.tfevents*',
        
    }
    
    def __init__(self, output_file="directory_tree.txt", 
                 exclude_dirs=None, exclude_files=None):
        self.output_file = output_file
        self.exclude_dirs = self.DEFAULT_EXCLUDE_DIRS.union(exclude_dirs or set())
        self.exclude_files = self.DEFAULT_EXCLUDE_FILES.union(exclude_files or set())
        self.output_lines = []
        self.tree_only_lines = []  # New list for storing tree structure without header
    
    def should_exclude(self, path):
        if path.is_dir():
            return path.name in self.exclude_dirs
        
        for pattern in self.exclude_files:
            if path.match(pattern):
                return True
        return False
    
    def generate_tree(self, directory, prefix="", is_last=True, exclude_script=None):
        directory_name = directory.name + "/"
        
        if prefix == "":
            current_prefix = "├── "
        else:
            current_prefix = prefix + ("└── " if is_last else "├── ")
        
        self.tree_only_lines.append(f"{current_prefix}{directory_name}")
        self.output_lines.append(f"{current_prefix}{directory_name}")
        
        items = [item for item in directory.iterdir() 
                if not self.should_exclude(item) and item.name != exclude_script]
        
        items.sort(key=lambda x: (not x.is_dir(), x.name.lower()))
        
        for index, item in enumerate(items):
            is_last_item = index == len(items) - 1
            new_prefix = prefix + ("    " if is_last else "│   ")
            
            if item.is_dir():
                self.generate_tree(item, new_prefix, is_last_item, exclude_script)
            else:
                file_prefix = new_prefix + ("└── " if is_last_item else "├── ")
                line = f"{file_prefix}{item.name}"
                self.output_lines.append(line)
                self.tree_only_lines.append(line)
    
    def save_tree(self, directory, exclude_script=None, use_clipboard=False):
        self.output_lines = []
        self.tree_only_lines = []  # Reset tree-only lines
        
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        abs_path = os.path.abspath(directory)
        self.output_lines.extend([
            f"Directory Tree generated on {timestamp}",
            f"Root: {abs_path}",
            ""
        ])
        
        self.generate_tree(directory, exclude_script=exclude_script)
        
        # Handle clipboard if requested
        if use_clipboard:
            try:
                pyperclip.copy('\n'.join(self.tree_only_lines))
                print("Directory tree structure has been copied to clipboard!")
            except Exception as e:
                print(f"Failed to copy to clipboard: {str(e)}")
        
        # Save to file
        output_path = Path(directory) / self.output_file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(self.output_lines))
        
        return output_path

def parse_args():
    parser = argparse.ArgumentParser(
        description='Generate a directory tree structure and save it to a file.'
    )
    parser.add_argument(
        '-d', '--directory',
        default='.',
        help='Directory to analyze (default: current directory)'
    )
    parser.add_argument(
        '-o', '--output',
        default='directory_tree.txt',
        help='Output file name (default: directory_tree.txt)'
    )
    parser.add_argument(
        '--exclude-dirs',
        nargs='*',
        help='Additional directories to exclude (space-separated)'
    )
    parser.add_argument(
        '--exclude-files',
        nargs='*',
        help='Additional file patterns to exclude (space-separated)'
    )
    parser.add_argument(
        '--clipboard',
        action='store_true',
        help='Copy tree structure to clipboard (without header info)'
    )
    return parser.parse_args()

def main():
    args = parse_args()
    
    # Convert directory to absolute path
    target_dir = Path(args.directory).resolve()
    if not target_dir.exists():
        print(f"Error: Directory '{args.directory}' does not exist")
        sys.exit(1)
    
    # Initialize TreeGenerator with command line arguments
    tree_gen = TreeGenerator(
        output_file=args.output,
        exclude_dirs=set(args.exclude_dirs or []),
        exclude_files=set(args.exclude_files or [])
    )
    
    # Generate and save the tree
    output_path = tree_gen.save_tree(target_dir, use_clipboard=args.clipboard)
    print(f"Directory tree has been saved to: {output_path}")

if __name__ == "__main__":
    main()