"""
CodeSense - AI-Powered Code Review Assistant
Flask Backend with Code Analysis Engine
"""
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import re
import ast
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)

class CodeAnalyzer:
    """Analyzes code and provides review feedback"""
    
    def __init__(self):
        self.issues = []
        self.metrics = {
            'total_lines': 0,
            'code_lines': 0,
            'comment_lines': 0,
            'blank_lines': 0,
            'functions': 0,
            'classes': 0,
            'complexity_score': 0
        }
    
    def analyze_code(self, code, language='python'):
        """Main analysis function"""
        self.issues = []
        self.metrics = {
            'total_lines': 0,
            'code_lines': 0,
            'comment_lines': 0,
            'blank_lines': 0,
            'functions': 0,
            'classes': 0,
            'complexity_score': 0
        }
        
        if language.lower() == 'python':
            return self.analyze_python(code)
        elif language.lower() == 'javascript':
            return self.analyze_javascript(code)
        else:
            return self.analyze_generic(code)
    
    def analyze_python(self, code):
        """Analyze Python code"""
        lines = code.split('\n')
        self.metrics['total_lines'] = len(lines)
        
        # Check syntax first
        try:
            tree = ast.parse(code)
            self._analyze_ast(tree)
        except SyntaxError as e:
            self.issues.append({
                'severity': 'CRITICAL',
                'category': 'Syntax Error',
                'line': e.lineno or 1,
                'message': f'Syntax error: {e.msg}',
                'suggestion': 'Fix the syntax error to make the code runnable',
                'code_snippet': self._get_code_snippet(lines, e.lineno or 1)
            })
        
        # Line-by-line analysis
        for line_num, line in enumerate(lines, 1):
            self._analyze_line_python(line_num, line, lines)
        
        # Calculate quality score
        quality_score = self._calculate_quality_score()
        
        return {
            'issues': self.issues,
            'metrics': self.metrics,
            'quality_score': quality_score,
            'summary': self._generate_summary()
        }
    
    def _analyze_ast(self, tree):
        """Analyze Python AST for functions and classes"""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                self.metrics['functions'] += 1
                self._check_function_complexity(node)
            elif isinstance(node, ast.ClassDef):
                self.metrics['classes'] += 1
    
    def _check_function_complexity(self, node):
        """Check function complexity"""
        complexity = 1  # Base complexity
        
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.For, ast.While, ast.ExceptHandler)):
                complexity += 1
        
        if complexity > 10:
            self.issues.append({
                'severity': 'WARNING',
                'category': 'Complexity',
                'line': node.lineno,
                'message': f'Function "{node.name}" has high complexity ({complexity})',
                'suggestion': 'Consider breaking this function into smaller functions',
                'code_snippet': f'def {node.name}(...)'
            })
        
        self.metrics['complexity_score'] += complexity
    
    def _analyze_line_python(self, line_num, line, all_lines):
        """Analyze individual Python line"""
        stripped = line.strip()
        
        # Count line types
        if not stripped:
            self.metrics['blank_lines'] += 1
        elif stripped.startswith('#'):
            self.metrics['comment_lines'] += 1
        else:
            self.metrics['code_lines'] += 1
        
        # Check line length
        if len(line) > 100:
            self.issues.append({
                'severity': 'INFO',
                'category': 'Style',
                'line': line_num,
                'message': f'Line too long ({len(line)} characters, max 100)',
                'suggestion': 'Break this line into multiple lines for better readability',
                'code_snippet': line[:80] + '...' if len(line) > 80 else line
            })
        
        # Check for common issues
        if 'print(' in stripped and not stripped.startswith('#'):
            self.issues.append({
                'severity': 'INFO',
                'category': 'Debug Code',
                'line': line_num,
                'message': 'Debug print statement found',
                'suggestion': 'Consider using logging instead of print() for production code',
                'code_snippet': stripped
            })
        
        # Check naming conventions
        if re.match(r'^\s*[A-Z][a-zA-Z]*\s*=', line):
            self.issues.append({
                'severity': 'WARNING',
                'category': 'Naming Convention',
                'line': line_num,
                'message': 'Variable name should be lowercase with underscores',
                'suggestion': 'Use snake_case for variable names (e.g., my_variable)',
                'code_snippet': stripped
            })
        
        # Check for bare except
        if re.match(r'^\s*except\s*:', line):
            self.issues.append({
                'severity': 'WARNING',
                'category': 'Error Handling',
                'line': line_num,
                'message': 'Bare except clause catches all exceptions',
                'suggestion': 'Specify the exception type (e.g., except ValueError:)',
                'code_snippet': stripped
            })
        
        # Check for TODO/FIXME
        if 'TODO' in stripped or 'FIXME' in stripped:
            self.issues.append({
                'severity': 'INFO',
                'category': 'Code Comment',
                'line': line_num,
                'message': 'TODO/FIXME comment found',
                'suggestion': 'Address this before final deployment',
                'code_snippet': stripped
            })
        
        # Check for == True/False
        if '== True' in stripped or '== False' in stripped:
            self.issues.append({
                'severity': 'INFO',
                'category': 'Pythonic Code',
                'line': line_num,
                'message': 'Unnecessary comparison with True/False',
                'suggestion': 'Use "if variable:" instead of "if variable == True:"',
                'code_snippet': stripped
            })
    
    def analyze_javascript(self, code):
        """Analyze JavaScript code"""
        lines = code.split('\n')
        self.metrics['total_lines'] = len(lines)
        
        for line_num, line in enumerate(lines, 1):
            stripped = line.strip()
            
            if not stripped:
                self.metrics['blank_lines'] += 1
            elif stripped.startswith('//') or stripped.startswith('/*'):
                self.metrics['comment_lines'] += 1
            else:
                self.metrics['code_lines'] += 1
            
            # Check for var usage
            if 'var ' in stripped:
                self.issues.append({
                    'severity': 'WARNING',
                    'category': 'Modern JavaScript',
                    'line': line_num,
                    'message': 'Use of "var" keyword',
                    'suggestion': 'Use "let" or "const" instead of "var" for better scoping',
                    'code_snippet': stripped
                })
            
            # Check for console.log
            if 'console.log(' in stripped:
                self.issues.append({
                    'severity': 'INFO',
                    'category': 'Debug Code',
                    'line': line_num,
                    'message': 'console.log() found',
                    'suggestion': 'Remove debug console.log() statements before production',
                    'code_snippet': stripped
                })
            
            # Check for == instead of ===
            if '==' in stripped and '===' not in stripped and '!=' in stripped:
                self.issues.append({
                    'severity': 'WARNING',
                    'category': 'Best Practice',
                    'line': line_num,
                    'message': 'Use of loose equality (==)',
                    'suggestion': 'Use strict equality (===) to avoid type coercion',
                    'code_snippet': stripped
                })
        
        quality_score = self._calculate_quality_score()
        
        return {
            'issues': self.issues,
            'metrics': self.metrics,
            'quality_score': quality_score,
            'summary': self._generate_summary()
        }
    
    def analyze_generic(self, code):
        """Generic code analysis for other languages"""
        lines = code.split('\n')
        self.metrics['total_lines'] = len(lines)
        
        for line in lines:
            if not line.strip():
                self.metrics['blank_lines'] += 1
            else:
                self.metrics['code_lines'] += 1
        
        quality_score = 70  # Default score for unknown languages
        
        return {
            'issues': [],
            'metrics': self.metrics,
            'quality_score': quality_score,
            'summary': f'Analyzed {self.metrics["total_lines"]} lines of code'
        }
    
    def _calculate_quality_score(self):
        """Calculate code quality score (0-100)"""
        score = 100
        
        # Deduct points for issues
        for issue in self.issues:
            if issue['severity'] == 'CRITICAL':
                score -= 20
            elif issue['severity'] == 'WARNING':
                score -= 5
            elif issue['severity'] == 'INFO':
                score -= 2
        
        # Bonus for comments
        if self.metrics['code_lines'] > 0:
            comment_ratio = self.metrics['comment_lines'] / self.metrics['code_lines']
            if 0.1 <= comment_ratio <= 0.3:
                score += 5
        
        # Deduct for high complexity
        avg_complexity = self.metrics['complexity_score'] / max(self.metrics['functions'], 1)
        if avg_complexity > 10:
            score -= 10
        
        return max(0, min(100, score))
    
    def _generate_summary(self):
        """Generate review summary"""
        critical = sum(1 for i in self.issues if i['severity'] == 'CRITICAL')
        warnings = sum(1 for i in self.issues if i['severity'] == 'WARNING')
        info = sum(1 for i in self.issues if i['severity'] == 'INFO')
        
        if critical > 0:
            status = 'Needs immediate attention'
        elif warnings > 5:
            status = 'Needs improvement'
        elif warnings > 0:
            status = 'Good with minor issues'
        else:
            status = 'Excellent code quality'
        
        return {
            'status': status,
            'total_issues': len(self.issues),
            'critical': critical,
            'warnings': warnings,
            'info': info
        }
    
    def _get_code_snippet(self, lines, line_num):
        """Get code snippet around error"""
        if line_num is None or line_num < 1:
            return ''
        idx = line_num - 1
        if idx < len(lines):
            return lines[idx]
        return ''

# Global analyzer instance
analyzer = CodeAnalyzer()

# Routes
@app.route('/')
def index():
    """Serve main page"""
    return render_template('index.html')

@app.route('/api/analyze', methods=['POST'])
def analyze():
    """Analyze code endpoint"""
    try:
        data = request.get_json()
        code = data.get('code', '')
        language = data.get('language', 'python')
        
        if not code:
            return jsonify({'error': 'No code provided'}), 400
        
        result = analyzer.analyze_code(code, language)
        result['timestamp'] = datetime.now().isoformat()
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health():
    """Health check"""
    return jsonify({
        'status': 'healthy',
        'service': 'CodeSense',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🤖 CodeSense - AI Code Review Assistant")
    print("="*60)
    print("\n✅ Server starting...")
    print("📝 Access the app at: http://localhost:5000")
    print("\n🔍 Features:")
    print("  • Code quality analysis")
    print("  • Bug detection")
    print("  • Style checking")
    print("  • Best practices review")
    print("\n" + "="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
