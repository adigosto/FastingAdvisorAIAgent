from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Optional, Any

TPercept = TypeVar('TPercept')
TAction = TypeVar('TAction')
TResult = TypeVar('TResult')
TExperience = TypeVar('TExperience')

class IPerceptionSource(ABC, Generic[TPercept]):
    @abstractmethod
    async def sense(self) -> Optional[TPercept]:
        pass

class IPolicy(ABC, Generic[TPercept, TAction]):
    @abstractmethod
    def think(self, percept: TPercept) -> TAction:
        pass

class IActuator(ABC, Generic[TAction, TResult]):
    @abstractmethod
    async def act(self, action: TAction) -> TResult:
        pass

class ILearningComponent(ABC, Generic[TExperience]):
    @abstractmethod
    async def learn(self, experience: TExperience):
        pass

class AgentRunner(ABC):
    @abstractmethod
    async def run_cycle(self) -> Any:
        """Executes one cycle of Sense -> Think -> Act -> Learn"""
        pass
    
    async def tick(self) -> Any:
        """
        Single execution step - can be called repeatedly for continuous execution.
        Default implementation calls run_cycle, but can be overridden for stateful execution.
        """
        return await self.run_cycle()
    
    async def step(self, input_data: Optional[Any] = None) -> Any:
        """
        Step method that accepts optional input and executes one cycle.
        Useful for continuous agent execution with external input.
        """
        if input_data is not None and hasattr(self, 'set_input'):
            self.set_input(input_data)
        return await self.tick()
