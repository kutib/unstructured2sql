"""
Command-line interface for unstructured2sql.
"""

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from pathlib import Path

from orchestration import WorkflowCoordinator, WorkflowState
from domain_discovery.domain_templates import DomainTemplates
from logger import setup_logger

console = Console()
logger = setup_logger(__name__)


@click.group()
def cli():
    """Unstructured2SQL - Automatic document analysis and SQL structuring."""
    pass


@cli.command()
@click.argument('paths', nargs=-1, required=True, type=click.Path(exists=True))
@click.option('--domain', '-d', help='Manually specify domain (overrides auto-detection)')
@click.option('--output', '-o', type=click.Path(), help='Output SQL file path')
def process(paths, domain, output):
    """
    Process documents and generate SQL schema.
    
    PATHS: One or more file or directory paths to process
    """
    console.print("\n[bold blue]Unstructured2SQL - Document Processing[/bold blue]\n")
    
    # Validate domain if provided
    if domain and domain not in DomainTemplates.list_domains():
        console.print(f"[red]Error:[/red] Unknown domain '{domain}'")
        console.print(f"Available domains: {', '.join(DomainTemplates.list_domains())}")
        return
    
    #Execute workflow
    with console.status("[bold green]Processing documents...") as status:
        coordinator = WorkflowCoordinator()
        result = coordinator.execute_workflow(list(paths), override_domain=domain)
    
    # Display results
    if result.state == WorkflowState.COMPLETE:
        console.print("✓ [green]Processing completed successfully![/green]\n")
        
        # Summary table
        summary = Table(title="Processing Summary")
        summary.add_column("Property", style="cyan")
        summary.add_column("Value", style="green")
        
        summary.add_row("Documents Processed", str(len(result.documents)))
        summary.add_row("Detected Domain", result.domain)
        summary.add_row("Confidence", f"{result.confidence:.1%}")
        summary.add_row("Tables Generated", str(len(result.schemas)))
        
        console.print(summary)
        console.print()
        
        # Show DDL
        console.print(Panel(result.ddl, title="Generated SQL DDL", border_style="blue"))
        
        # Save to file if requested
        if output:
            output_path = Path(output)
            output_path.write_text(result.ddl)
            console.print(f"\n✓ SQL saved to: [cyan]{output}[/cyan]")
    
    else:
        console.print(f"[red]✗ Processing failed:[/red] {result.error}")


@cli.command()
def list_domains():
    """List available domain templates."""
    console.print("\n[bold blue]Available Domain Templates[/bold blue]\n")
    
    table = Table()
    table.add_column("Domain", style="cyan", no_wrap=True)
    table.add_column("Description", style="white")
    table.add_column("Tables", justify="right", style="green")
    
    for domain_name in DomainTemplates.list_domains():
        template = DomainTemplates.get_template(domain_name)
        description = template.get("description", "")
        num_tables = len(template.get("tables", {}))
        
        table.add_row(domain_name, description, str(num_tables))
    
    console.print(table)
    console.print()


@cli.command()
@click.argument('domain')
def show_template(domain):
    """Show schema template for a specific domain."""
    if domain not in DomainTemplates.list_domains():
        console.print(f"[red]Error:[/red] Unknown domain '{domain}'")
        console.print(f"Available domains: {', '.join(DomainTemplates.list_domains())}")
        return
    
    template = DomainTemplates.get_template(domain)
    
    console.print(f"\n[bold blue]Domain Template: {domain}[/bold blue]\n")
    console.print(f"[italic]{template.get('description', '')}[/italic]\n")
    
    # Show tables
    for table_name, table_def in template.get("tables", {}).items():
        table = Table(title=f"Table: {table_name}")
        table.add_column("Column", style="cyan")
        table.add_column("Type", style="green")
        
        for col_name, col_type in table_def.get("columns", {}).items():
            table.add_row(col_name, col_type)
        
        console.print(table)
        console.print()


def main():
    """Main entry point."""
    try:
        cli()
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        logger.exception("CLI error")


if __name__ == "__main__":
    main()
