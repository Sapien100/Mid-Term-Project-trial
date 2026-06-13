import typer

app = typer.Typer(help="Mobile Money Fraud Forensic Investigation Toolkit")

@app.command()
def info():
    """Display information about MOFFIT."""
    print("MOFFIT (Mobile Money Fraud Forensic Investigation Toolkit)")

# If there is only one command, Typer treats it as the default command and does not nest it.
# To force nesting, we add a dummy command or use add_typer (which is overkill here),
# or we can just leave it as the main command if that's all we have for now,
# but since the test might expect `moffit info` to work based on the Makefile `run` target:
@app.callback(invoke_without_command=True)
def callback(ctx: typer.Context):
    """
    Mobile Money Fraud Forensic Investigation Toolkit
    """
    if ctx.invoked_subcommand is None:
        pass

def main():
    app()

if __name__ == "__main__":
    main()
