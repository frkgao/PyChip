# API

## 函数


```{py:function} logic(width:int = None) -> Logic
Logic的构造函数，用于定义Container中的成员
:param int width: 信号位宽。默认值为None，意味着PyChip会自动推断该信号的位宽
:return: 新的Logic对象
```

## 类

### Public


````{py:class} RawModule()

::: {attention}
该类为抽象基类，不能被实例化，用户需要定义自己的派生类并覆盖其中的`__init__`方法
:::

Base: [BaseModule](#BaseModule)
````

````{py:class} Module(BaseModule)
自带默认时钟和复位的模块基类

::: {attention}
该类为抽象基类，不能被实例化，用户需要定义自己的派生类并覆盖其中的`__init__`方法
:::

Base: [BaseModule](#BaseModule)
```{py:attribute} clock
:type: Input
模块的默认时钟
```
```{py:attribute} reset_n
:type: Input
模块的默认复位
```
````


````{py:class} Wire(RealCell)
线网类型，对应verilog中的wire类型
Base: [](#RealCell)

::: {warning}
该类型为final 类，无法被继承
:::

:final:
```{py:method} __init__(width: int = None)
初始化wire信号
:param int|None width: 信号位宽。默认值为None，意味着PyChip会自动推断该信号的位宽
```
````

````{py:class} Reg(RealCell)
无复位寄存器

Base: [](#RealCell)

::: {warning}
该类型为final 类，无法被继承
:::


:final:
```{py:method} __init__(width: int = None)-> Reg
初始化Reg
:param int width: 信号位宽。默认值为None，意味着PyChip会自动推断该信号的位宽
```
```{py:method} set_clock(clock: RealCell)-> Reg
为当前寄存器设置时钟pin
:param RealCell clock: 连接到寄存器的时钟pin上的信号
:return: Self
```
```{py:method} set_clock_edge(edge: bool) -> Reg
设置当前寄存器的触发沿
:param bool edge:`True`： 上升沿;`False`：下降沿
:return: Self
```
````

````{py:class} RegInit(RealCell)
带异步复位的寄存器

Base: [](#RealCell)

::: {warning}
该类型为final 类，无法被继承
:::
:final:
```{py:method} __init__(width: int = None, init: Num = None)
初始化RegInit
:param int width: 信号位宽。默认值为None，意味着PyChip会自动推断该信号的位宽
:param Num init: 复位值。默认值为0
```
```{py:method} set_clock(clock: RealCell) -> RegInit
为当前寄存器设置时钟pin
:param RealCell clock: 连接到寄存器的时钟pin上的信号
:return: Self
```
```{py:method} set_clock_edge(edge: bool) -> RegInit
设置当前寄存器的触发沿
:param bool edge:`True`： 上升沿;`False`：下降沿
:return: Self
```
```{py:method} set_reset(reset: RealCell) -> RegInit
为当前寄存器设置复位信号
:param RealCell clock: 连接到寄存器的复位pin上的信号
:return: Self
```
```{py:method} set_reset_edge(edge: bool) -> RegInit
设置当前寄存器复位信号的触发沿
:param bool edge:`True`：高有效复位;`False`：低有效复位
:return: Self
```
```{py:method} set_reset_value(reset_value: Num) -> RegInit
改变寄存器的复位值
:param Num reset_value:新的寄存器复位值
:return: Self
```
````


````{py:class} Input(Logic)
输入端口

Base: [](#Logic)
::: {warning}
该类型为final 类，无法被继承
:::
::: {warning}
和Verilog类似，PyChip中的Input对象无法被转换成寄存器，因此调用其as_reg()和as_reg_init()会触发异常
:::

:final:
```{py:method} __init__(width:int)
模块输入的构造函数，用于定义模块的输入端口
:param width: 输入端口的位宽，必须为正数
:type width: int
```
```{py:method} as_reg()
**raises Exception**: 输入端口无法被转换成寄存器
```
```{py:method} as_reg_init(init: Optional[Num] = None)
**raises Exception**: 输入端口无法被转换成寄存器
```
````

````{py:class} Output(Logic)
输入端口

Base: [](#Logic)
::: {warning}
该类型为final 类，无法被继承
:::
:final:
```{py:method} __init__(width:int)
模块输入的构造函数，用于定义模块的输入端口
:param width: 输入端口的位宽，必须为正数
:type width: int
```
````

````{py:class} Container(BaseCell)
容器基类

Base: [](#BaseCell)

::: {attention}
该类为抽象基类，不能被实例化，用户需要定义自己的派生类并覆盖其中的`__init__`方法
:::
```{py:method} as_input() -> Container
将容器和容器内所有成员转换为输入端口
:return: Self
```
```{py:method} as_output() -> Container
将容器和容器内所有成员转换为输出端口
:return: Self
```
```{py:method} as_inout() -> Container
将容器和容器内所有成员转换为IO端口
:return: Self
```
```{py:method} as_reg() -> Container
将容器内所有成员的类型转换为无复位寄存器
:return: Self
```
```{py:method} as_reg_init() -> Container
将容器内所有成员的类型转换为带复位的寄存器，所有成员的复位值默认为`'0`
:return: Self
```
````

````{py:class} Interface(Container)
容器基类

Base: [](#Container)

::: {attention}
该类为抽象基类，不能被实例化，用户需要定义自己的派生类并覆盖其中的`__init__`方法
:::

````


### Private

::: {warning}
用户在任何时候都不应该直接例化和继承本章节中的类型
:::


````{py:class} BaseModule()
所有模块的基类
```{py:method} __init__() -> BaseModule:
模块初始化，**用户必须覆盖该方法**
```
```{py:method} set_default_clk(clk: RealCell) -> None
设置模块内部的全局默认时钟
:param RealCell clk: 被设置为默认时钟的信号
```
```{py:method} set_default_rst(rst: RealCell) -> None
设置模块内部的全局默认复位
:param RealCell rst: 被设置为默认复位的信号
```
````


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

```{py:method} reduce(operator: Literal["+", "&", "|", "^"]) -> Cell
对当前信号种每个bit执行指定的运算并返回结果，支持加法、与、和异或操作

其中 "+" 操作相当于计算多bit信号中1的个数

:param str operator: 运算类型，只能在["+", "&", "|", "^"]种选择
:return: reduce操作的结果
```
```{py:method} andR() -> Cell
相当于执行`reduce("&")`
:return: 所有bit与的结果
```
```{py:method} orR() -> Cell
相当于执行`reduce("|")`
:return: 所有bits或的结果
```
```{py:method} xorR() -> Cell
相当于执行`reduce("^")`
:return: 所有bit异或的结果
```
````


````{py:class} RealCell(Cell)
所有信号的基类

Base: [](#Cell)

```{py:method} match(*args: Union[Cell, str, Iterable[Cell], Iterable[str]]) -> Cell

对信号进行匹配操作

:param  *args:

    1. 可以是数字
    2. 可以是另一个信号
    3. 可以是字符串代表的数字
    4. 上述多种参数：最终的结果为对每个参数做匹配的结果的逻辑与

:return: 匹配表达式
```

```{py:method} as_signed() -> RealCell
声明该信号为signed信号
:return: Self
```
````

````{py:class} Logic(RealCell)
Logic类型，用于定义Container的成员，对应SystemVerilog中的logic类型，默认为wire

Base: [](#RealCell)

```{py:method} as_reg() -> Reg
将该信号转换为Reg类型
:return: 转换为Reg之后的信号
```
```{py:method} as_reg_init(init: Optional[Num] = None) -> RegInit
将该信号转换为RegInit类型
:param Num init: 寄存器复位值，默认为0
:return: 转换为RegInit之后的信号
```
```{py:method} as_input() -> Logic
将自身转换为Input端口
:return: Self
```
```{py:method} as_output() -> Logic
将自身转换为Output端口
:return: Self
```
````

````{py:class} Num(Cell)
Base: [](#Cell)

硬件数值类型，表示RTL中的数字，可以参与算术或逻辑运算

不支持的运算和操作

* 切片`[]`
* 赋值`@=`
* reduce操作，包括：`reduce()`, `andR()`, `orR()`, `xorR()`
````


````{py:class} Vector(Container)
容器基类

Base: [](#Container)

````

````{py:class} MixedVector(Vector)
容器基类

Base: [](#Vector)

````