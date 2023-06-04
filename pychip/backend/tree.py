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

class SimpleTree():
    '''
    节点可以在多个tree上, 所以不能判断是否是root, parent, leaf
    同一层使用单向链表实现
    '''

    def __init__(self) -> None:
        self.first_child    = None      # 树的第一个子节点
        self.next_sibling   = None      # 树的下一个兄弟节点 
        self.child_num      = 0  
        self.data           = None     

    def add_sibling(self,node):
        '''
        添加兄弟节点
        '''
        self.next_sibling = node

    def add_child(self,node):
        if self.first_child is None:
            # 空节点，需要新建节点
            self.first_child = node
            self.last_child  = self.first_child
        else:
            # 非空节点，需要在最后一个子节点上添加新的节点
            self.last_child.add_sibling(node)
            self.last_child = node
        
        self.child_num +=1

    

class Tree():
    def __init__(self) -> None:
        self.first_child :Tree    = None      # 树的第一个子节点
        self.last_child  :Tree    = None      # 树的最后一个子节点，添加子节点时使用
        self.next_sibling:Tree    = None      # 树的下一个兄弟节点
        self.parent               = None      # 父节点        

    def add_sibling(self,node):
        '''
        添加兄弟节点
        '''
        node.parent       = self.parent
        self.next_sibling = node
        
    def add_parent(self,node):
        self.parent = node

    def add_child(self,node):
        if self.first_child is None:
            # 空节点，需要新建节点
            self.first_child = node
            self.last_child  = self.first_child
        else:
            # 非空节点，需要在最后一个子节点上添加新的节点
            self.last_child.add_sibling(node)
            self.last_child = node

        node.add_parent(self)

    def insert_node_to_head(self,node):
        if self.first_child is None:
            self.add_child(node)
        else:
            node.add_sibling(self.first_child)    
            self.first_child = node        

    def get_root(self):
        if self.is_root():
            return self
        else:
            return self.parent.get_root()

    def is_leaf(self):
        '''
        判断是否为叶子节点
        '''
        return (self.first_child is None)

    def is_root(self):
        return (self.parent is None)

    def copy(self,other):
        self.parent         = other.parent
        self.first_child    = other.first_child    
        self.last_child     = other.last_child     
        self.next_sibling   = other.next_sibling