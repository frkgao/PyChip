'''
Copyright 2023 gaoxuchao

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
'''

from typing import Literal, Union, Iterable, Optional, List
from pychip.backend.node import WireNode, OperatorNode, RegNode, ContainerNode, NumNode
from pychip.comm.comm import verilog_range, width_type_check, ValueWidth
from pychip.comm.log import ERROR, ADD_ERROR, ADD_WARNING
from pychip.backend.branch import Branch
from pychip.frontend.base_cell import BaseCell
from pychip.comm.log import ADD_ERROR


def op_comm(self,other,op:str):
    tmp_op_cell = Cell(OperatorNode(op))
    if self.__node__.is_number():
        self.__node__.assign_list = (other.__node__,)
    elif other.__node__.is_number():
        other.__node__.assign_list = (self.__node__,)
    tmp_op_cell.__node__.assign_list = (self.__node__,other.__node__)
    return tmp_op_cell  

def mon_op_comm(self,op:str,op_num:int,pos:bool = True):
    
    tmp_op_cell = Cell(OperatorNode("mon_op"))
    tmp_op_cell.__node__.op_info     = (pos,op,op_num)
    tmp_op_cell.__node__.assign_list = (self.__node__,)
    return tmp_op_cell 

def comm_op_wrapper(self,other,op_str:str):
    if type(other) == int:
        return mon_op_comm(self,op_str,other,False)
    elif isinstance(other,Cell):
        return op_comm(self,other,op_str)  
    else:
        ADD_ERROR(6,self.__node__,other,op_str)   

def right_op_wrapper(self,other,op_str:str):
    if type(other) == int:
        return mon_op_comm(self,op_str,other)
    else:
        ADD_ERROR(6,self.__node__,other,op_str)

def reduce_op(cell,op_str):
        tmp_op_cell = Cell(OperatorNode("reduce"))
        tmp_op_cell.__node__.op_info = op_str
        tmp_op_cell.__node__.assign_list = (cell.__node__,)
        return tmp_op_cell      


class Cell(BaseCell):
    '''
    器件类，数字和硬件器件的基类
    '''
    def __init__(self,node):
        super().__init__(node)

    def reduce(self,operator:Literal["+","-","&","|","^"]):
        '''
        reduce operator, support operator [+, -, &, |, ^]
        '''
        if operator not in ("+","-","&","|","^"):
            ADD_ERROR(11,self.__node__,operator)
        else:
            return reduce_op(self,operator)       


    def andR(self):
        return self.reduce('&')

    def orR(self):
        return self.reduce('|')

    def xorR(self):
        return self.reduce("^")

    def __add__(self,other):
        '''
         "+" 操作符重载
        '''
        return comm_op_wrapper(self,other,"+")

    def __sub__(self,other):
        '''
        "-" 操作符重载
        '''
        return comm_op_wrapper(self,other,"-")

    def __mul__(self,other):
        '''
        "*" 操作符重载
        '''
        return comm_op_wrapper(self,other,"*")

    def __truediv__(self,other):
        '''
        "/" 操作符重载
        '''
        return comm_op_wrapper(self,other,"/")

    def __mod__(self,other):
        return comm_op_wrapper(self,other,"%")

    def __lt__(self,other):
        return comm_op_wrapper(self,other,"<")

    def __le__(self,other):
        return comm_op_wrapper(self,other,"<=")

    def __eq__(self,other):
        return comm_op_wrapper(self,other,"==")

    def __ne__(self,other):
        return comm_op_wrapper(self,other,"!=")

    def __gt__(self,other):
        return comm_op_wrapper(self,other,">")

    def __ge__(self,other):
        return comm_op_wrapper(self,other,">=")

    def __and__(self,other):
        return comm_op_wrapper(self,other,"&")

    def __or__(self,other):
        return comm_op_wrapper(self,other,"|")

    def __xor__(self,other):
        return comm_op_wrapper(self,other,"^")

    def __invert__(self):
        return reduce_op(self,"~")    

    def __rshift__(self,other):
        return comm_op_wrapper(self,other,">>")

    def __lshift__(self,other):
        return comm_op_wrapper(self,other,"<<")
    
    def arith_rshift(self,other):
        return comm_op_wrapper(self,other,">>>")

    # right operator
    def __rmul__(self,other):
        '''
        常数乘法，只能在切片中使用，如：
        cell_c @= cell_a[n * cell_b]
        '''
        return right_op_wrapper(self,other,"*")

    def __radd__(self,other):
        '''
        常数加法，只能在切片中使用，如：
        cell_c @= cell_a[n + cell_b]
        '''
        return right_op_wrapper(self,other,"+")     

    def __rsub__(self,other):
        '''
        常数加法，只能在切片中使用，如：
        cell_c @= cell_a[n + cell_b]
        '''
        return right_op_wrapper(self,other,"-")

    def __op_get_no_step(self,start:int,stop:int):
        '''
        连续切片, 只需要生成OP临时变量
        '''
        range_str = "[{}:{}]".format(start,stop)
        tmp_op_cell = Cell(OperatorNode("slice"))
        tmp_op_cell.__node__.op_info = (range_str,max(start,stop),min(start,stop))
        tmp_op_cell.__node__.assign_list = (self.__node__,)
        return tmp_op_cell 

    def __op_get_step(self,sel_list:List[int]):
        '''
        带有step的切片操作，生成新的cell
        '''

        tmp_op_cell = Cell(OperatorNode("slice_step"))
        tmp_op_cell.__node__.op_info    = (sel_list,max(sel_list),min(sel_list))
        tmp_op_cell.__node__.assign_list= (self.__node__,)

        return tmp_op_cell

    def __op_slice_cell(self,start,width:int):
        '''
        生成多bit的Mux
        cell[cell:width], width为任意整数
        '''
        tmp_op_cell = Cell(OperatorNode("bus_mux"))
        sel_pos = "+" if width > 0 else "-"
        tmp_op_cell.__node__.op_info = (sel_pos,abs(width),abs(width))
        tmp_op_cell.__node__.assign_list = (self.__node__,start.__node__)
        return tmp_op_cell     

    def __op_bit_sel(self,bit_sel:int):
        '''
        位选择，输出单比特结果
        cell[n], n >= 0
        '''   
        range_str = "[{}]".format(bit_sel)

        tmp_op_cell = Cell(OperatorNode("slice"))
        tmp_op_cell.__node__.op_info       = (range_str,bit_sel,bit_sel)
        tmp_op_cell.__node__.assign_list   = (self.__node__,)
        return tmp_op_cell 

    def __op_bit_mux(self,sel):
        '''
        单比特MUX
        bus[cell]
        '''
        tmp_op_cell = Cell(OperatorNode("bit_mux"))
        tmp_op_cell.__node__.op_info = ("rsvd",1,1)
        tmp_op_cell.__node__.assign_list= (self.__node__,sel.__node__)
        return tmp_op_cell         


    def __getitem__(self,key):
        '''
        重载 [] 操作符
        '''
        
        if type(self.__node__) is OperatorNode:
            raise TypeError("Cannot use [] on result of operator!")

        if isinstance(key,slice):
            if isinstance(key.start,(int,float)) and isinstance(key.stop,(int,float)):
                # start和stop都是int
                key_start = int(key.start) if isinstance(key.start,float) else key.start
                key_stop  = int(key.stop) if isinstance(key.stop,float) else key.stop
                if key.step is not None:
                    # 存在step
                    if isinstance(key.step,(int,float)): # stop,start,step必须全部是int
                        key_step  = int(key.step) if isinstance(key.step,float) else key.step
                        # 检查step是否合法
                        if key_step == 0 or (key_start <= key_stop and key_step < 0) or (key_start >= key_stop and key_step > 0):
                            raise ValueError("Illegal Step, please Check!")

                        if key_step == 1 or key_step == -1:
                            # 相当于没有step
                            return self.__op_get_no_step(key_start,key_stop)
                        else:
                            sel_list = verilog_range(key_start,key_stop,key_step)

                            return self.__op_get_step(sel_list)
                    else:
                        raise TypeError("Error type found in step of Slice, step must be int")
                else:
                    # 没有step
                    return self.__op_get_no_step(key_start,key_stop)
            elif isinstance(key.start,Cell):
                # start是cell
                if isinstance(key.stop,(int,float)):
                    key_stop  = int(key.stop) if isinstance(key.stop,float) else key.stop
                    if key.step is None:
                        return self.__op_slice_cell(key.start,key_stop)
                    else:
                        raise TypeError("Step in Slice of Cell must be of num")
                      
            else:
                raise TypeError("Error type found in slice of Cell")
                
        elif isinstance(key,(int,float)):
            # 位选择
            key_ = int(key) if isinstance(key,float) else key
            return self.__op_bit_sel(key_)
            
        elif isinstance(key,Cell):
            # MUX
            return self.__op_bit_mux(key)
        else:
            raise TypeError("Error type found in []")


class RealCell(Cell):
    '''
    RTL级的器件类型
    '''
    def __init__(self, node):
        super().__init__(node)

    def __imatmul__(self,other):
        '''
         @= 操作符重载
        '''
        if not isinstance(other,(Branch,Cell)):
            ADD_ERROR(7,self.__node__,other)
        elif isinstance(other,Branch):
            if self.__node__.independent_flag == False:
                self.__node__.assign_list = None
                self.__node__.branch_driver = None
            self.__branch__(other)
            for node in other._tree_node.leaf_node_list:
                if isinstance(node,ContainerNode):
                    ADD_ERROR(7,self.__node__,node)
            self.__node__.as_independent_cell()
        else:
            # 如果已存在直接赋值，则会覆盖之前的赋值
            self.__node__.assign_list = (other.__node__,)
            self.__node__.as_independent_cell()
            if other.__node__.is_number():
                other.__node__.assign_list = (self.__node__,)

        return self

    def as_input(self):
        '''
        将Cell类型转换为Input类型
        '''
        self.__node__.set_input()
        return self


    def as_output(self):
        '''
        将Cell类型转换为Output类型
        '''
        self.__node__.set_output()
        return self

    @property
    def is_input(self)->bool :
        return self.__node__.is_input()

    @property
    def is_output(self) ->bool :
        return self.__node__.is_output()

    def flipped(self):
        if self.is_input :
            return self.as_output()
        elif self.is_output:
            return self.as_input()
        else:
            return self
        
    def __match_cell(self,other:Cell):
        if other.__node__.is_number() or other.__node__.is_wire() or other.__node__.is_reg():
            return self == other
        else:
            raise TypeError("only can compare between cells of number/reg/wire")

    def __match_pattern(self,pattern:str):
        tmp_str = pattern.replace("_","").lower()
        base_type = tmp_str[0]
        if base_type != "b" and base_type != "h":
            ERROR(99,f"Format error, the pattern must begin with the 'b' or 'h', But input Pattern is {pattern}")
        base      = 2 if base_type == "b" else 16
        tmp_str = tmp_str[1:]
        cmp_step = 1  if base_type == "b" else 4
        legal_char = "01" if base_type == "b" else ("0123456789abcd")
        cmp_len = len(tmp_str) * cmp_step
        cmp_sections = []
        cmp_str_tmp = []
        start_loc = cmp_len - 1
        for char in tmp_str:
            cmp_len -= cmp_step
            if char == "x":
                if len(cmp_str_tmp) != 0:
                    cmp_sections.append((start_loc,cmp_len,"".join(cmp_str_tmp)))
                    cmp_str_tmp.clear()
                start_loc = cmp_len - 1
            elif char in legal_char:
                cmp_str_tmp.append(char)
            else :
                raise TypeError(f"Found illegal char: {char} in pattern '{pattern}'")

        if len(cmp_str_tmp) != 0:
            cmp_sections.append((start_loc,cmp_len,"".join(cmp_str_tmp)))
            cmp_str_tmp.clear()

        match_all_cell = Cell(OperatorNode("&&"))
        match_all_cell.__node__.assign_list = []
        for cmp_section in cmp_sections:
            tmp_cell = self[cmp_section[0]:cmp_section[1]]
            num_node = NumNode()
            num_node.value = int(cmp_section[2],base)
            num_node.base = base_type
            num_node._width = cmp_section[0] - cmp_section[1] + 1
            match_op = Cell(OperatorNode("=="))
            match_op.__node__.assign_list = (tmp_cell.__node__,num_node)
            match_all_cell.__node__.assign_list.append(match_op.__node__)
        return match_all_cell

    def match(self,*args:Union[Cell,str,Iterable[Cell],Iterable[str]]):
        """Match the cell with number, pattern or other signals

        1. Match with Number 
            a.match(Bin(1)) -> a == 'b1
        2. Match with signals
            a.match(b) -> a == b
        3. Match with pattern
            a.match('b011X_0010') -> a[7:5] == 3'b001 && a[3:0] == 4'b0010
            a.match('hx900_AbCd') -> a[27:16] == 12'h900 && a[15:0] == 16'habcd
        4. Multiple matches
            a.match(Bin(4), 'b011x_0010') ->
            (a = 'b100) || (a[7:5] == 3'b001 && a[3:0] == 4'b0010)

        Raises:
            TypeError: If arguments are not Number/Signal or illegal pattern

        """

        tmp_op_cell = Cell(OperatorNode("||"))
        tmp_op_cell.__node__.assign_list = []
        for i in range(len(args)):
            if isinstance(args[i],Cell):
                tmp_cell = self.__match_cell(args[i])
            elif isinstance(args[i],str):
                tmp_cell = self.__match_pattern(args[i])
            else:
                raise TypeError("cannot match the cell or pattern{args[i]}")
            tmp_op_cell.__node__.assign_list.append(tmp_cell.__node__)
        return tmp_op_cell


class RegCell(RealCell):
    '''
    无复位（同步复位）寄存器
    '''
    def __init__(self):
        super().__init__(RegNode())

    def set_clock(self,clock:RealCell):
        if self.__node__.default_clk is not clock.__node__:
            self.__node__.default_clk = clock.__node__
            self.__node__.as_independent_cell()
        
        return self

    def set_clock_edge(self,edge:bool):
        if self.__node__.clk_posedge != edge:
            self.__node__.as_independent_cell()
            self.__node__.clk_posedge = edge

        return self


class RegInitCell(RegCell):
    '''
    异步复位寄存器
    tip: 同步复位请使用RegCell
    '''
    def __init__(self):
        super().__init__()
        self.__node__.reset_flag = True

    def set_reset(self,reset:RealCell):
        if  self.__node__.default_rst is not reset.__node__:
            self.__node__.default_rst = reset.__node__
            self.__node__.as_independent_cell()
        return self


    def set_reset_edge(self,edge:bool):
        if self.__node__.reset_active_edge != edge:
            self.__node__.as_independent_cell()
            self.__node__.reset_active_edge = edge
        return self

    def set_reset_value(self,reset_value):
        self.__node__.reset_value = reset_value.__node__
        self.__node__.reset_flag = True
        return self

class Num(Cell):
    '''
    Num 是一种Cell
    '''
    def __init__(self,value:int, width:int = None, signed:bool = None,base:str = "d"):
        self.__node           = NumNode()
        self.__node__.base    = base
        self.__node__.signed  = signed

        # sign Check
        if signed is None:
            self.__node__.signed = (value < 0)
        elif value < 0 and signed == False:
            ADD_WARNING(2,self.__node__,value)
            self.__node__.signed = True
        else:
            self.__node__.signed = signed

        # Width Check
        min_with = ValueWidth(value,signed)
        self.__node__.min_width = min_with

        tmp_width = width_type_check(width,self)

        if tmp_width is None:
            self.__node__._width = tmp_width
        elif min_with <= tmp_width:
            self.__node__._width = tmp_width
        else:
            ADD_ERROR(5,self.__node__,tmp_width,value,min_with)
            self.__node__._width = min_with
        self.__node__.value = value
    
    def __imatmul__(self,other):
        # 禁止赋值
        raise TypeError("Error:assign(@=) something to a Num Cell")

    def __getitem__(self, key):
        # 禁止切片
        raise TypeError("Error:Cannot get slice of a Num")

    def __setitem__(self,key,value):
        raise TypeError("Error:Cannot setitem of a Num")


    def reduce(self,operator):
        '''
        not support reduce operation
        '''
        raise TypeError("Error: Num not support reduce operation")

    def andR(self):
        '''
        not support reduce operation
        '''
        raise TypeError("Error: Num not support reduce operation")

    def orR(self):
        '''
        not support reduce operation
        '''
        raise TypeError("Error: Num not support reduce operation")

    def xorR(self):
        '''
        not support reduce operation
        '''
        raise TypeError("Error: Num not support reduce operation")


    def _set_depend(self,cell:Cell):
        self.__node__.assign_list = (cell.__node__,)
        return self

    @property
    def __node__(self):
        '''
        获取Cell中的Node
        '''
        return self.__node


def wire(width:Optional[int] = None):
    '''
    线网类型：
        width: positive int;\n 
        Width will be inferred automatically if it is not setted
    '''
    
    tmp_cell = RealCell(WireNode())
    tmp_cell.__node__._width = width_type_check(width,tmp_cell)

    return tmp_cell


def reg(width:Optional[int] = None):
    '''
    无复位寄存器：
        width: positive int;\n 
        Width will be inferred automatically if it is set to None 
    '''

    
    tmp_cell = RegCell()
    tmp_cell.__node__._width = width_type_check(width,tmp_cell)

    return tmp_cell

def reg_init(width:Optional[int] = None,init:Num = None):
    '''
    异步复位寄存器
        width: 位宽, 必须为正整数
        init : 复位值, 默认为0\n
    '''

    tmp_cell = RegInitCell()
    tmp_cell.__node__._width = width_type_check(width,tmp_cell)
    if not init is None:
        tmp_cell.__node__.set_reset_value(init.__node__)
    else:
        tmp_cell.__node__.set_reset_value(init)
    return tmp_cell