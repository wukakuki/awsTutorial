import {Context, util} from '@aws-appsync/utils';
import * as ddb from '@aws-appsync/utils/dynamodb'
import {DynamoDBKey} from "@aws-appsync/utils/dynamodb";
import {PutInput} from "@aws-appsync/utils/lib/dynamodb-helpers";

interface SendFriendRequest extends Record<string, any> {
    toUser: string;
}

interface UserAttribute {
    Name: string,
    Value: string,
}

interface User {
    Username: string,
    Attributes: UserAttribute[],
}

interface SendFriendRequest_Stash extends Record<string, any> {
    identityValue: string;
    user: User;
    friendStatus: string;
    createdAt: number;
    updatedAt: number;
}

export type SendFriendRequestContext<
    TArgs extends Record<string, any> = SendFriendRequest,
    TStash extends Record<string, any> = SendFriendRequest_Stash,
    TPrev extends Record<string, any> | undefined = Record<string, any>,
    TSource extends Record<string, any> | undefined = Record<string, any>,
    TResult = any,
> = Context<TArgs, TStash, TPrev, TSource, TResult>;

type key = {
    toUser: string;
    fromUser: string;
    friendStatus: string;
    createdAt: number;
    updatedAt: number;
}

export function request(ctx: SendFriendRequestContext) {
    if (ctx.stash.friendStatus === 'ACTIVE#accepted') {
        util.error("You're already friends with that user. ", "AlreadyExists")
    }
    if (ctx.stash.friendStatus === 'PENDING#sent' || ctx.stash.friendStatus === 'PENDING#received') {
        util.error("You or that user have already sent friend request. ", "AlreadyExists")
    }
    const key: DynamoDBKey<key> = {
        toUser: ctx.stash.identityValue,
        fromUser: ctx.stash.user.Username,
    }

    const putInput: PutInput<key> = {
        key: key,
        item: {
            friendStatus: 'PENDING#received',
            createdAt: ctx.stash.createdAt,
            updatedAt: ctx.stash.updatedAt,
        },
        condition: {
            or: [
                {
                    toUser: {
                        attributeExists: false,
                    }
                },
                {
                    fromUser: {
                        attributeExists: false,
                    }
                }
            ]

        }
    }

    return ddb.put(
        putInput
    )
}

export function response(ctx: SendFriendRequestContext) {
    if (ctx.error) {
        util.error(ctx.error.message, ctx.error.type)
    } else {
        return ctx.result;
    }
}