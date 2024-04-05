# API

## 函数

### Input

```{py:function} Input(width:int) -> InPort
模块输入的构造函数，用于定义模块的输入端口
:param width: 输入端口的位宽，必须为正数
:type width: int
:return: the new input port
:rtype: InPort
```

### Output

```{py:function} Output(width:int = None) -> OutPort
模块输出的构造函数，用于定义模块的输出端口
:param width: 输出端口的位宽，必须为正数。默认值为None，意味着如果用户不设置位宽，PyChip会进行自动推断该信号的位宽
:type width: int | None
:return: the new output port
:rtype: OutPort
```

### InOut

```{py:function} InOut(width:int) -> InOutPort
模块输出的构造函数，用于定义模块的输出端口
:param width: IO端口的位宽，必须为正数。
:type width: int
:return: the new in-out port
:rtype: InOutPort
```


## 类

### Public

::: {attention}
用户应该通过继承Public类型的方式对电路的接口和功能进行抽象和封装
:::

#### BaseModule

````{py:class} BaseModule()
所有模块的基类
```{py:method} __init__() -> BaseModule:
模块初始化，**用户必须重载该方法**
```
```{py:method} set_default_clk(clk: RealCell) -> NoReturn
设置模块内部的全局默认时钟
:param RealCell clk: 被设置为默认时钟的信号
```
```{py:method} set_default_rst(rst: RealCell) -> NoReturn
设置模块内部的全局默认复位
:param RealCell rst: 被设置为默认复位的信号
```
````

#### RawModule

同 [BaseModule](#BaseModule)

#### Module

````{py:class} Module(BaseModule)
自带默认时钟和复位的模块基类

基类: [BaseModule](#BaseModule)
```{py:attribute} clock
:type: InputCell
模块的默认时钟
```
```{py:attribute} reset_n
:type: InputCell
模块的默认复位
```
````

### Private

::: {attention}
用户在任何时候都只应该通过PyChip提供的函数来获取某个Private类的实例，不能直接例化或继承某个Private类型
:::

````{py:class} BaseCell()
所有Cell的基类

```{py:method} is_input() -> bool
当前信号是否为input port
:return: 当前信号是input port：`True`，否则为`False`
:rtype: bool
```
```{py:method} is_output() -> bool
当前信号是否为output port
:return: 当前信号是output port：`True`，否则为`False`
:rtype: bool
```
```{py:method} is_io() -> bool
当前信号是否为IO port
:return: 当前信号是input/output/inout port：`True`，否则为`False`
:rtype: bool
```
````


````{py:class} Cell(BaseCell)
所有信号和运算操作的基类。

Base: [](#BaseCell)

```{py:method} reduce(operator: Literal["+", "&", "|", "^"]) -> Cell:
对当前信号种每个bit执行指定的运算并返回结果，支持加法、与、和异或操作

其中 "+" 操作相当于计算多bit信号中1的个数

:param str operator: 运算类型，只能在["+", "&", "|", "^"]种选择
:rtype: Cell
:return: reduce操作的结果
```
```{py:method} andR() -> Cell
相当于执行`reduce("&")`
:param None None:
:return: 所有bit与的结果
:rtype: Cell
```
```{py:method} orR() -> Cell
相当于执行`reduce("|")`
:param None None:
:return: 所有bits或的结果
:rtype: Cell
```
```{py:method} xorR() -> Cell
相当于执行`reduce("^")`
:param None None:
:return: 所有bit异或的结果
:rtype: Cell
```
````


````{py:class} RealCell(Cell)
所有信号的基类

Base: [](#Cell)

```{py:method} match(*args: Union[Cell, str, Iterable[Cell], Iterable[str]])

对信号进行匹配操作

:param  *args:

    1. 可以是数字
    2. 可以是另一个信号
    3. 可以是字符串代表的数字
    4. 上述多种参数：最终的结果为对每个参数做匹配的结果的逻辑与

:rtype: Cell
:return: 匹配表达式
```

```{py:method} as_signed() -> RealCell
声明该信号为signed信号
:param None None:
:return: Self
:rtype: RealCell
```
````

````{py:class} Wire(RealCell)

线网类型，对应verilog中的wire类型

Base: [](#RealCell)
````

````{py:class} Logic(Wire)

Logic类型，对应SystemVerilog中的logic类型，默认为wire

Base: [](#Wire)

```{py:method} as_reg() -> RegCell
将该信号转换为Reg类型
:return: 转换为Reg之后的信号
:rtype: RegCell
```

```{py:method} as_reg_init(init: Optional[Num] = None) -> RegCell
将该信号转换为RegInit类型
:return: 转换为RegInit之后的信号
:rtype: RegInitCell
```

````