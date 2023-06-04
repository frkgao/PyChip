API
=====

函数
-----------

.. _input_func_label:

Input
^^^^^^

.. py:function:: Input(width:int = None)

    获取一个新的输入信号

    width必须为正数，如果使用默认值 ``None`` ，PyChip会自动推断该信号的位宽

   :param width: The width of new signal
   :type width: int or ``None``
   :return: An input cell
   :rtype: InputCell



.. _Output_func_label:

Output
^^^^^^

.. py:function:: Output(width:int = None)

    获取一个新的输出信号

    width必须为正数，如果使用默认值 ``None`` ，PyChip会自动推断该信号的位宽

   :param width: The width of new signal
   :type width: int or ``None``
   :return: An output cell
   :rtype: OutputCell




.. _wire_func_label:

wire
^^^^^^

.. py:function:: wire(width:int = None)

    获取一个新的线网

    width必须为正数，如果使用默认值 ``None`` ，PyChip会自动推断该信号的位宽

   :param width: The width of new signal
   :type width: int or ``None``
   :return: A wire cell
   :rtype: RealCell



.. _reg_func_label:

reg
^^^^^^

.. py:function:: reg(width:int = None)

    获取一个新的无复位寄存器

    width必须为正数，如果使用默认值 ``None`` ，PyChip会自动推断该信号的位宽

   :param width: The width of new signal
   :type width: int or ``None``
   :return: A register cell without reset
   :rtype: RegCell



.. _reg_init_func_label:

reg_init
^^^^^^^^^^

.. py:function:: reg_init(width:int = None, init:Num=None)

    获取一个新的带复位寄存器

    width必须为正数，如果使用默认值 ``None`` ，PyChip会自动推断该信号的位宽
    init用来指定寄存器复位值，如果使用默认值 ``None`` ，则指定复位值为零

   :param width: The width of new signal
   :param init: The reset value of new register
   :type width: int or ``None``
   :type init: Num
   :return: A register cell with reset
   :rtype: RegInitCell


.. _vector_func_label:

vector
^^^^^^

.. py:function:: vector(n:int,cell:BaseCell)

    获取一个新的向量，向量中的每个信号都相同

   :param n: The Num of cells in the vector, must > 0
   :type n: int
   :param cell: The template of cell in vector
   :type n: BaseCell
   :return: A vector that contains same cells
   :rtype: Vector


.. _mixed_vector_func_label:

mixed_vector
^^^^^^^^^^^^^^^^^^

.. py:function:: mixed_vector(elements:Iterable[BaseCell])

    获取一个新的混合向量，元素之间可能有不同类型和参数

   :param elements: The Num of cells in the vector, must > 0
   :type elements: Iterable[BaseCell]
   :return: A mixed vector that contains different cells
   :rtype: MixedVector


.. _dec_func_label:

Dec
^^^^^^^^^^^^^^^^^^

.. py:function:: Dec(num:int,width:int = None, signed :bool = None)

    返回一个十进制数

    * 如果 ``signed`` 使用默认值 ``None`` ，PyChip自动根据 ``num`` 推断符号位： ``num`` 大于0，默认返回无符号数，否则返回有符号数。

    * 如果 ``width`` 使用默认值 ``None`` ，PyChip自动根据 ``num`` 和  ``signed`` 推断该数值需要的最小位宽：

   :param num:  numeric literal
   :type elements: int
   :param width:  the width of numeric
   :type width: int
   :param signed:  signed of the numeric, ``True`` if the num is signed, otherwise ``False``. 
   :type bool: int
   :return: A hardware numeric in decimal
   :rtype: Num

.. _bin_func_label:

Bin
^^^^^^^^^^^^^^^^^^

.. py:function:: Bin(num:int,width:int = None, signed :bool = None)

    返回一个二进制数

    符号位和位宽推断规则同 :ref:`dec_func_label` 

   :param num:  numeric literal
   :type elements: int
   :param width:  the width of numeric
   :type width: int
   :param signed:  signed of the numeric, ``True`` if the num is signed, otherwise ``False``. 
   :type bool: int
   :return: A hardware numeric in binary
   :rtype: Num

.. _hex_func_label:

Hex
^^^^^^^^^^^^^^^^^^

.. py:function:: Hex(num:int,width:int = None, signed :bool = None)

    返回一个十六进制数

    符号位和位宽推断规则同 :ref:`dec_func_label` 

   :param num:  numeric literal
   :type elements: int
   :param width:  the width of numeric, pychip will 
   :type width: int
   :param signed:  signed of the numeric, ``True`` if the num is signed, otherwise ``False``. 
   :type bool: int
   :return: A hardware numeric in hexadecimal
   :rtype: Num

类型
------

Private
^^^^^^^^^^^

.. important:: 
    
    用户不应该直接使用以下类型，包括继承和例化实例



.. py:class:: BaseCell
    
    所有Cells类型的基类

    .. py:property:: is_io

        ``True`` if self is Input or Output, else ``False``

        :type: bool


.. py:class:: Cell(BaseCell)
    
    非容器类型的基类，支持各种操作符 


.. py:class:: RealCell(Cell)
    
    信号基类，同时也是线网对象的类型

    .. py:method:: reduce(self,operator:str)

        按照指定方式对器件执行归约操作

        :param operator: 归约操作类型，目前只支持 ``+, -, &, |, ^```
        :type n: str
        :return: Result of reduce operation
        :rtype: RealCell        
    
    .. py:method:: as_input(self)

        将自身转换成输入信号并返回

        :return: self
        :rtype: RealCell

    .. py:method:: as_output(self)

        将自身转换成输出信号并返回

        :return: self
        :rtype: RealCell

    .. py:method:: flipped(self)

        如果自身是IO，则反向后返回

        :return: self
        :rtype: RealCell


    .. py:property:: is_input

        ``True`` if self is Input else ``False``

        :type: bool


    .. py:property:: is_output

        ``True`` if self is Output else ``False``

        :type: bool


.. py:class:: InputCell(RealCell)
    
    输入信号类

.. py:class:: OutputCell(RealCell)
    
    输出信号类


.. py:class:: RegCell(RealCell)
    
    寄存器基类，同时也是无复位寄存器类型

    时钟默认为模块的主时钟，上升沿触发

    .. py:method:: set_clock(self,clock:RealCell):

        设置触发器的触发沿

        :param clock: The clock of this register
        :type clock: RealCell     
        :return: self
        :rtype: RegCell        


    .. py:method:: set_clock_edge(self,edge:bool):

        设置触发器的触发沿

        :param edge: The clock-active edge of this register, set ``True`` if positive edge, else set ``False``   
        :type edge: bool           
        :return: self
        :rtype: RegCell


.. py:class:: RegInitCell(RegCell)
    
    复位寄存器类型，默认异步复位

    复位默认为模块的默认复位，低有效

    .. py:method:: set_reset(self,reset:RealCell):

        设置本寄存器的复位信号

        :param reset: The reset of this register
        :type reset: RealCell           
        :return: self
        :rtype: RegInitCell    

    .. py:method:: set_reset_edge(self,edge:bool):

        设置本寄存器的复位沿

        :param edge: The reset-active edge of this register, set ``True`` if positive edge, else set ``False``   
        :type edge: bool           
        :return: self
        :rtype: RegInitCell

    .. py:method:: asSyncRstReg(self):

        将本寄存器转换为同步复位寄存器

        :return: self
        :rtype: RegInitCell

    .. py:method:: set_reset_value(self,reset_value:Num):

        设置寄存器的复位值

        :param reset_value: The reset value of this register
        :type reset_value: Num           
        :return: self
        :rtype: RegInitCell


.. py:class:: Num(Cell)
    
    数值字面量类


.. py:class:: Vector(Container)

    向量类型

    .. py:method:: reduce(self,operator:str)

        按照指定方式对向量中所有元素执行归约操作

        :param operator: 归约操作类型，目前只支持 ```+, -, *, &, |, ^```
        :type n: str
        :return: Result of reduce operation
        :rtype: BaseCell        
    

.. py:class:: MixedVector(Vector)

    混合向量类型


.. py:class:: BaseModule()

    模块基类

    .. py:method:: set_default_clk(self, clk:RealCell)

        设置模块默认时钟

        :param clk: The signal connected to default clock of module
        :type clk: RealCell
        :return: self
        :rtype: BaseModule     

    .. py:method:: set_default_rst(self, clk:RealCell)

        设置模块默认复位

        :param rst: The signal connected to default reset of module
        :type rst: RealCell
        :return: self
        :rtype: BaseModule   


Public
^^^^^^^^^^^

.. note:: 

    用户可以通过继承下列类来对接口、信号、电路进行抽象和封装

.. _module_class_label:

Module
''''''''''''

.. py:class:: Module(BaseModule)

    模块类

    .. py:attribute:: clock

        模块的默认时钟

        :type: RealCell

 
    .. py:attribute:: reset_n

        模块的默认复位

        :type: RealCell
   

.. _raw_module_class_label:

RawModule
''''''''''''

.. py:class:: RawModule(BaseModule)

    没有默认的时钟复位


.. _bb_class_label:

BlackBox
''''''''''''

.. py:class:: BlackBox(BaseModule)

    黑盒模块

    .. py:method:: set_bb_file_path(self,file_path:str,is_filelist:bool=False)

        设置黑盒的文件地址，可以是filelist

        :param file_path: The file path of BlackBox
        :type file_path: str
        :param is_filelist: If file in file_path is a file list 
        :type is_filelist: bool
        :return: None


.. _container_class_label:

Container
''''''''''''

.. py:class:: Container(BaseCell)

    信号（单元）的容器，用户可以通过继承来自定义容器
    
    .. py:method:: as_input(self)

        将内部所有信号转换为输入信号后返回本容器

        :return: self
        :rtype: Container


    .. py:method:: as_output(self)

        将内部所有信号转换为输出信号后返回本容器

        :return: self
        :rtype: Container

    .. py:method:: flipped(self)

        将内部所有输入/输出信号的方向翻转后返回本容器

        :return: self
        :rtype: Container


    .. py:method:: as_reg(self)
        
        使用当前的对象作为模板，创建新的容器，并将新容器中所有信号都转换为无复位寄存器

    .. py:method:: as_reg_init(self,init:Num)

        使用当前的对象作为模板，创建新的容器，并将新容器中所有信号都转换为复位寄存器


        :param init: The reset value of new register
        :type init: Num or ``None``

    .. py:method:: as_wire(self)

        使用当前的对象作为模板，创建新的容器，并将新容器中所有信号都转换为线网


.. _interface_class_label:

Interface
''''''''''''

.. py:class:: Interface(Container)

    IO信号（单元）的容器，用户可以通过继承来封装模块接口