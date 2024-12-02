import ast

from mutpy import utils
from mutpy.operators import copy_node
from mutpy.operators.arithmetic import AbstractArithmeticOperatorReplacement
from mutpy.operators.base import MutationOperator, MutationResign


class ArgumentValueChanger(MutationOperator):
    def mutate_Call(self, node):
        # Look for keyword arguments with the target name
        for keyword in node.keywords:
            if keyword.arg == "inplace":
                # Replace the value with the new value
                v = not keyword.value
                keyword.value = ast.Constant(value=v)
                return node  # Return the modified node
        # No matching argument found, skip mutation
        raise MutationResign()

class FloatValueChanger(MutationOperator):
    #1280
    @copy_node
    def mutate_Call_float64attr(self, node):
        if isinstance(node.func, ast.Attribute) and node.func.attr == 'float64':
            node.func.attr = 'float32'
            return node
        raise MutationResign()
    
    #405, 1934
    @copy_node
    def mutate_Assign_float64(self, node):
        if(isinstance(node.value, ast.IfExp)):
            # print(node.value.orelse)
            if(isinstance(node.value.orelse, ast.Attribute)):
                if(node.value.orelse.attr=="float64"):
                    node.value.orelse.attr="float32"
                    return node
        raise MutationResign()
    
    #400, 1053
    @copy_node
    def mutate_Call_float64arg(self, node):
        if(len(node.args)>0):
            # print(node.args)
            if(isinstance(node.args[0], ast.Attribute) and node.args[0].attr == 'float64'):
                node.args[0].attr = 'float32'
                return node
        raise MutationResign()

    #1248
    @copy_node
    def mutate_If_float64(self, node):
        # print(node.body) 
        if(len(node.body)>0):
            if(isinstance(node.body[0], ast.Assign)):
                # print(node.body[0].value)
                if(isinstance(node.body[0].value, ast.IfExp)):
                    if(isinstance(node.body[0].value.body, ast.Attribute)):
                        if node.body[0].value.body.attr=="float64":
                            node.body[0].value.body.attr="float32"
                            return node
        raise MutationResign()
    
    # def mutate_Call_float32attr(self, node):
    #     if isinstance(node.func, ast.Attribute) and node.func.attr == 'float64':
    #         node.func.attr = 'float32'
    #         return node
    #     raise MutationResign()

    # def mutate_If_float32(self, node):
    #     # print(node.body)
    #     if(len(node.body)>0):
    #         if(isinstance(node.body[0], ast.Assign)):
    #             # print(node.body[0].value)
    #             if(isinstance(node.body[0].value, ast.IfExp)):
    #                 if(isinstance(node.body[0].value.orelse, ast.Attribute) and node.body[0].value.orelse.attr=="float32"):
    #                     node.body[0].value.orelse.attr = "float64"
    #                     return node
    #     raise MutationResign()

    #not needed        
    # def mutate_If_float642(self, node):
    #     # print(node.body)
    #     if(len(node.body)>0):
    #         if(isinstance(node.body[0], ast.Assign)):
    #             # print(node.body[0].value)
    #             if(isinstance(node.body[0].value, ast.IfExp)):
    #                 if(isinstance(node.body[0].value.orelse, ast.Attribute) and node.body[0].value.orelse.attr=="float64"):
    #                     node.body[0].value.orelse.attr = "float32"
    #                     return node
    #     raise MutationResign()

    
class ComplexValueChanger(MutationOperator):
    def mutate_Call(self, node):
        if isinstance(node.func, ast.Attribute) and node.func.attr == 'complex64':
            node.func.attr = 'complex128'
            return node
        elif isinstance(node.func, ast.Attribute) and node.func.attr == 'complex128':
            node.func.attr = 'complex64'
            return node
        raise MutationResign()

class AssignmentOperatorReplacement(AbstractArithmeticOperatorReplacement):
    def should_mutate(self, node):
        return isinstance(node.parent, ast.AugAssign)

    @classmethod
    def name(cls):
        return 'ASR'


class BreakContinueReplacement(MutationOperator):
    def mutate_Break(self, node):
        return ast.Continue()

    def mutate_Continue(self, node):
        return ast.Break()


class ConstantReplacement(MutationOperator):
    FIRST_CONST_STRING = 'mutpy'
    SECOND_CONST_STRING = 'python'

    def mutate_Num(self, node):
        return ast.Num(n=node.n + 1)

    def mutate_Str(self, node):
        if utils.is_docstring(node):
            raise MutationResign()

        if node.s != self.FIRST_CONST_STRING:
            return ast.Str(s=self.FIRST_CONST_STRING)
        else:
            return ast.Str(s=self.SECOND_CONST_STRING)

    def mutate_Str_empty(self, node):
        if not node.s or utils.is_docstring(node):
            raise MutationResign()

        return ast.Str(s='')

    @classmethod
    def name(cls):
        return 'CRP'


class SliceIndexRemove(MutationOperator):
    def mutate_Slice_remove_lower(self, node):
        if not node.lower:
            raise MutationResign()

        return ast.Slice(lower=None, upper=node.upper, step=node.step)

    def mutate_Slice_remove_upper(self, node):
        if not node.upper:
            raise MutationResign()

        return ast.Slice(lower=node.lower, upper=None, step=node.step)

    def mutate_Slice_remove_step(self, node):
        if not node.step:
            raise MutationResign()

        return ast.Slice(lower=node.lower, upper=node.upper, step=None)


class SelfVariableDeletion(MutationOperator):
    def mutate_Attribute(self, node):
        try:
            if node.value.id == 'self':
                return ast.Name(id=node.attr, ctx=ast.Load())
            else:
                raise MutationResign()
        except AttributeError:
            raise MutationResign()


class StatementDeletion(MutationOperator):
    def mutate_Assign(self, node):
        return ast.Pass()

    def mutate_Return(self, node):
        return ast.Pass()

    def mutate_Expr(self, node):
        if utils.is_docstring(node.value):
            raise MutationResign()
        return ast.Pass()

    @classmethod
    def name(cls):
        return 'SDL'
