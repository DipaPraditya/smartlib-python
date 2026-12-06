# DAL
from dal.book_dal import bookDAL
from dal.book_author_dal import bookAuthorDAL

from dal.member_dal import memberDAL
from dal.member_phone_dal import memberPhoneDAL

from dal.loan_dal import loanDAL

from dal.return_dal import returnDAL


# Service
from buissnes.book_service import BookService
from buissnes.book_author_service import BookAuthorService

from buissnes.member_service import MemberService
from buissnes.member_phone_service import MemberPhoneService

from buissnes.loan_service import LoanService

from buissnes.return_service import ReturnService

from buissnes.transaction_service import TransactionService


# INISIALISASI DAL

# Book
book_dal = bookDAL()
book_author_dal = bookAuthorDAL()

# Member
member_dal = memberDAL()
member_phone_dal = memberPhoneDAL()

# Loan
loan_dal = loanDAL()

# Return
return_dal = returnDAL()


# INISIALISASI SERVICE

# Book
book_author_service = BookAuthorService(book_author_dal)
book_service = BookService(book_dal, book_author_service)

# Member
member_phone_service = MemberPhoneService(member_phone_dal)
member_service = MemberService(
    member_dal,
    member_phone_service
)

# Loan
loan_service = LoanService(
    loan_dal
)

# Return
return_service = ReturnService(
    return_dal,
)

#Transaction
transaction_service = TransactionService(

    loan_service,
    return_service,
    book_service,
    member_service,
)