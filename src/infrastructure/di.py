"""Dependency injection configuration using Dishka."""
from dishka import Container, make_container
from dishka.providers import Provider, Scope, provide

from src.infrastructure.gateways.task_gateway import TaskGateway, TasksListGateway


class InfrastructureProvider(Provider):
    """Provider for infrastructure layer dependencies."""
    
    scope = Scope.REQUEST
    
    @provide
    def task_gateway(self) -> TaskGateway:
        """Provide TaskGateway instance."""
        return TaskGateway()
    
    @provide
    def tasks_list_gateway(self) -> TasksListGateway:
        """Provide TasksListGateway instance."""
        return TasksListGateway()


def create_container() -> Container:
    """Create and configure the dependency injection container."""
    return make_container(
        InfrastructureProvider(),
    )