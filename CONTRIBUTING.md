# Contributing to Modern Grocy

First off, thank you for considering contributing to Modern Grocy! It's people like you that make Modern Grocy such a great tool.

## Code of Conduct

This project and everyone participating in it is governed by our commitment to creating a welcoming and inclusive environment. Please be respectful and constructive in your communications.

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check existing issues to avoid duplicates. When creating a bug report, include:

- **Clear title and description**
- **Steps to reproduce** the issue
- **Expected behavior** vs **actual behavior**
- **Screenshots** if applicable
- **Environment details** (OS, browser, Docker version, etc.)

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, include:

- **Clear title and description**
- **Use case** - why this would be useful
- **Possible implementation** - if you have ideas
- **Examples** from other projects if applicable

### Pull Requests

1. **Fork the repo** and create your branch from `main`
2. **Make your changes** following our code style
3. **Add tests** if you've added code
4. **Update documentation** as needed
5. **Ensure tests pass** with `make test`
6. **Format your code** with `make format`
7. **Submit the pull request**

## Development Setup

```bash
# Fork and clone
git clone https://github.com/YOUR_USERNAME/Modern_Grocy.git
cd Modern_Grocy

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up pre-commit hooks (optional but recommended)
pip install pre-commit
pre-commit install

# Run tests
make test

# Start development environment
make dev
```

## Code Style Guidelines

### Python

- Follow **PEP 8**
- Use **Black** for formatting: `make format`
- Maximum line length: **127 characters**
- Use **type hints** where appropriate
- Write **docstrings** for functions and classes

Example:
```python
def add_stock(product_id: int, amount: float) -> Dict:
    """
    Add stock for a product.
    
    Args:
        product_id: The product ID
        amount: Amount to add
        
    Returns:
        API response dictionary
    """
    pass
```

### JavaScript

- Use **ES6+** features
- Use **const** and **let**, not **var**
- Use **async/await** for promises
- Add **JSDoc comments** for functions
- Keep functions **small and focused**

Example:
```javascript
/**
 * Add stock for a product
 * @param {number} productId - The product ID
 * @param {number} amount - Amount to add
 * @returns {Promise<Object>} API response
 */
async function addStock(productId, amount) {
    // Implementation
}
```

### CSS

- Use **CSS custom properties** for theming
- Follow **BEM naming** convention when appropriate
- Keep styles **modular** and **reusable**
- Use **responsive units** (rem, em, %)

## Testing Guidelines

### Write Tests For:

- All new features
- Bug fixes
- API wrapper methods
- Route handlers

### Test Structure:

```python
def test_feature_name():
    """Test description"""
    # Arrange
    setup_test_data()
    
    # Act
    result = function_to_test()
    
    # Assert
    assert result == expected_value
```

### Running Tests:

```bash
# Run all tests
make test

# Run specific test file
pytest tests/test_grocy_api.py

# Run with coverage
make test-verbose

# Run specific test
pytest tests/test_grocy_api.py::TestGrocyAPI::test_get_products
```

## Commit Messages

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```
feat(api): add support for batch operations

Add methods to add/remove multiple items at once
Improves efficiency for bulk operations

Closes #123
```

```
fix(mobile): correct quantity button alignment

The plus/minus buttons were misaligned on small screens
```

## Documentation

- Update README.md for user-facing changes
- Update docstrings for code changes
- Add code comments for complex logic
- Update QUICKSTART.md if setup changes

## Review Process

1. **Automated checks** run on all PRs
2. **Maintainer review** - at least one approval required
3. **Testing** - all tests must pass
4. **Documentation** - must be updated if needed

## Project Structure

```
app/          - Backend application code
static/       - Frontend assets (CSS, JS)
templates/    - HTML templates
tests/        - Test files
.github/      - GitHub Actions workflows
```

## Questions?

Feel free to open an issue with the `question` label or start a discussion.

## Attribution

This Contributing guide is adapted from open source contributing guides and best practices.

Thank you for contributing! 🎉
