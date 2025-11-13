# Contributing to Control4 HVAC Data Exporter

Thank you for your interest in contributing! This project was created to help others export data from Control4 HVAC systems.

## How to Contribute

### Reporting Issues

If you encounter problems:

1. Check existing issues first
2. Provide detailed information:
   - Control4 system version
   - Driver version (if known)
   - Error messages
   - Steps to reproduce

### Suggesting Enhancements

Have an idea? Open an issue with:
- Clear description of the enhancement
- Use case / why it's needed
- Example implementation (if applicable)

### Code Contributions

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes**
   - Follow existing code style
   - Add comments for complex logic
   - Update documentation if needed
4. **Test your changes**
   - Test with real Control4 system if possible
   - Verify no regressions
5. **Commit with clear messages**
   ```bash
   git commit -m "Add feature: description"
   ```
6. **Push and create pull request**
   ```bash
   git push origin feature/your-feature-name
   ```

### Documentation Contributions

Documentation improvements are always welcome:
- Fix typos or unclear explanations
- Add examples
- Improve API documentation
- Translate to other languages

## Development Setup

```bash
# Clone your fork
git clone https://github.com/yourusername/control4-hvac-data-exporter.git
cd control4-hvac-data-exporter

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Make your changes
# ...

# Test
python scripts/export_data.py
```

## Code Style

- Follow PEP 8 for Python code
- Use meaningful variable names
- Add docstrings to functions
- Keep functions focused and small
- Comment complex logic

## Testing

- Test with real Control4 systems when possible
- Verify data accuracy
- Check edge cases (no data, large datasets, etc.)
- Test error handling

## Areas Needing Help

- **Additional driver support** - Test with other Control4 HVAC drivers
- **Data visualization** - Add graphing/plotting capabilities
- **Export formats** - Support JSON, Parquet, database formats
- **Real-time monitoring** - Live data streaming
- **Configuration UI** - Web interface for configuration
- **Multi-controller** - Support for multiple controllers
- **Documentation** - More examples and tutorials

## Questions?

Open an issue or start a discussion. We're here to help!

## Code of Conduct

Be respectful and constructive. We're all here to learn and help each other.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
